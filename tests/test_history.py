"""History integrity, bounded workers, backpressure, migration and failure recovery."""

import asyncio
from dataclasses import asdict
import json
import sqlite3
import threading
import time

import httpx
import pytest

from quantaris.api import create_app
from quantaris.config import Settings
from quantaris.persistence import BatchWriter, EventStore, PersistenceBackpressure, StorageCapacityError
from quantaris.runtime import Engine, now_ms
from test_domain import snapshot


def record(sequence=1):
    return {"schema_version": 2, **asdict(snapshot(sequence=sequence))}


def test_additive_legacy_migration_and_future_schema_rejection(tmp_path):
    path = str(tmp_path / "legacy.db")
    connection = sqlite3.connect(path)
    connection.execute(
        "CREATE TABLE events(id INTEGER PRIMARY KEY,received_ms INTEGER NOT NULL,payload TEXT NOT NULL)"
    )
    connection.execute(
        "INSERT INTO events VALUES(1,1000,?)", (json.dumps({"schema_version": 1, **asdict(snapshot())}),)
    )
    connection.commit()
    connection.close()
    store = EventStore(path)
    assert store.connection.execute("PRAGMA user_version").fetchone()[0] == 3
    assert store.reconstruct("test", "BTC-USD")["bids"] == [["100.01", "0.10"]]
    assert store.replay()[0]["schema_version"] == 1  # migration preserves original payload
    store.connection.execute("PRAGMA user_version=999")
    store.close()
    with pytest.raises(ValueError, match="newer"):
        EventStore(path)


def test_retention_anchors_and_bounded_cursor_replay():
    store = EventStore(":memory:")
    store.append(snapshot())
    store.append(snapshot(sequence=2, received_time_ms=2000))
    store.append(snapshot(kind="delta", sequence=3, previous_sequence=2, received_time_ms=3000))
    assert store.prune(2500) == 1
    page = store.replay(limit=1)
    assert page[0]["sequence"] == 2
    assert store.replay(after_id=page[0]["event_id"])[0]["sequence"] == 3
    reconstructed = store.reconstruct("test", "BTC-USD", at_ms=2500)
    assert reconstructed["sequence"] == 2 and reconstructed["historical"] and reconstructed["stale"]
    assert store.reconstruct("test", "BTC-USD")["sequence"] == 3
    assert store.prune(4000) == 2
    with pytest.raises(ValueError, match="snapshot"):
        store.reconstruct("test", "BTC-USD")
    for bounds in ({"since_ms": -1}, {"after_id": -1}, {"limit": 0}):
        with pytest.raises(ValueError):
            store.replay(**bounds)
    store.close()


def test_replay_rejects_missing_sequence_instead_of_inventing_history():
    store = EventStore(":memory:")
    store.append(snapshot())
    store.append(snapshot(kind="delta", sequence=3, previous_sequence=2))
    with pytest.raises(ValueError, match="gap"):
        store.reconstruct("test", "BTC-USD")
    store.close()


def test_consistent_backup_restore_and_non_overwrite(tmp_path):
    original = EventStore(str(tmp_path / "source.db"))
    original.append(snapshot())
    backup, restored = str(tmp_path / "backup.db"), str(tmp_path / "restored.db")
    original.backup(backup)
    with pytest.raises(FileExistsError):
        original.backup(backup)
    EventStore.restore(backup, restored)
    with pytest.raises(FileExistsError):
        EventStore.restore(backup, restored)
    reopened = EventStore(restored)
    assert reopened.reconstruct("test", "BTC-USD")["bids"] == [["100.01", "0.10"]]
    assert reopened.connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    original.close()
    reopened.close()


def test_disk_free_and_file_budget_thresholds_fail_without_partial_commit(tmp_path, monkeypatch):
    store = EventStore(str(tmp_path / "market.db"), min_free_bytes=1024)
    store.append(snapshot())
    disk = type("Disk", (), {"free": 100})()
    monkeypatch.setattr("quantaris.persistence.shutil.disk_usage", lambda path: disk)
    with pytest.raises(StorageCapacityError, match="free-space"):
        store.append(snapshot(sequence=2))
    assert len(store.replay()) == 1
    store.min_free_bytes = 0
    store.max_bytes = 1
    disk.free = 10**10
    with pytest.raises(StorageCapacityError, match="budget"):
        store.append(snapshot(sequence=2))
    assert len(store.replay()) == 1
    store.close()


def test_writer_byte_budget_and_closed_state_are_observable():
    store = EventStore(":memory:")
    writer = BatchWriter(store, max_queue_bytes=1)
    with pytest.raises(PersistenceBackpressure, match="byte budget"):
        writer.submit([(record(), 1)])
    assert writer.metrics()["rejected_events"] == 1
    assert writer.metrics()["dropped_events"] == 1
    assert writer.metrics()["events_written"] == 0
    writer.close()
    with pytest.raises(PersistenceBackpressure):
        writer.submit([(record(), 2)])
    store.close()


def test_writer_batch_commit_retry_does_not_acknowledge_failed_transaction():
    class IntermittentStore:
        def __init__(self):
            self.failed = threading.Event()
            self.recover = threading.Event()
            self.records = []

        def append_batch(self, records):
            if not self.recover.is_set():
                self.failed.set()
                raise sqlite3.OperationalError("injected disk exhaustion")
            self.records.extend(records)

    store = IntermittentStore()
    writer = BatchWriter(store, flush_seconds=0.001)
    writer.submit([(record(), 1)])
    assert store.failed.wait(2)
    assert writer.metrics()["events_written"] == 0
    assert writer.metrics()["queue_depth"] == 1
    with pytest.raises(PersistenceBackpressure):
        writer.flush()
    store.recover.set()
    deadline = time.monotonic() + 2
    while writer.error and time.monotonic() < deadline:
        time.sleep(0.01)
    writer.flush()
    assert len(store.records) == 1
    assert writer.metrics()["events_written"] == 1
    assert writer.metrics()["queue_depth"] == 0
    assert writer.committed_tokens[("test", "BTC-USD")] == 1
    writer.close()


async def test_slow_storage_does_not_block_ingestion_or_api(tmp_path):
    app = create_app(Settings(db=str(tmp_path / "live.db")), adapters=[])
    async with app.router.lifespan_context(app):
        engine = app.state.engine
        append = engine.store.append_batch
        entered = threading.Event()
        release = threading.Event()

        def slow(records):
            entered.set()
            release.wait(3)
            append(records)

        engine.store.append_batch = slow
        start = time.perf_counter()
        await engine.submit(snapshot(received_time_ms=now_ms()))
        assert await asyncio.to_thread(entered.wait, 2)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app), base_url="http://localhost"
        ) as client:
            response = await asyncio.wait_for(client.get("/api/v1/status"), timeout=1)
            assert response.status_code == 200
            assert response.json()["persistence"]["events_written"] == 0
            assert response.json()["books"][0]["durable"] is False
        assert time.perf_counter() - start < 1.5
        release.set()
        await asyncio.to_thread(engine.writer.flush)
        assert engine.snapshot()["books"][0]["durable"] is True


async def test_shutdown_drains_accepted_events_and_retains_checkpoint(tmp_path):
    path = str(tmp_path / "durable.db")
    engine = Engine(Settings(db=path, checkpoint_seconds=1), [])
    await engine.start()
    await engine.submit(snapshot(received_time_ms=now_ms()))
    engine._last_checkpoint[("test", "BTC-USD")] = 0
    futures = []
    for sequence in range(2, 52):
        futures.append(
            await engine.enqueue(
                snapshot(
                    kind="delta", sequence=sequence, previous_sequence=sequence - 1, received_time_ms=now_ms()
                )
            )
        )
    await asyncio.gather(*futures)
    await engine.close()
    restored = EventStore(path)
    assert restored.reconstruct("test", "BTC-USD")["sequence"] == 51
    assert any(row.get("checkpoint") for row in restored.replay())
    restored.close()


async def test_ingress_resource_exhaustion_is_bounded_and_reported():
    engine = Engine(Settings(db=":memory:", ingress_queue_size=1), [])
    future = await engine.enqueue(snapshot())
    with pytest.raises(RuntimeError, match="queue exhausted"):
        await engine.enqueue(snapshot(sequence=2))
    assert engine.snapshot()["ingress"]["rejected_events"] == 1
    future.cancel()
    # Start the consumer before graceful shutdown, as in production.
    await engine.start()
    await engine.close()


def test_failed_shutdown_reports_uncommitted_history():
    class FailedStore:
        def append_batch(self, records):
            raise OSError("injected permanent disk failure")

    writer = BatchWriter(FailedStore(), flush_seconds=0.001)
    writer.submit([(record(), 1)])
    deadline = time.monotonic() + 2
    while writer.error is None and time.monotonic() < deadline:
        time.sleep(0.01)
    with pytest.raises(PersistenceBackpressure, match="uncommitted"):
        writer.close()
    assert writer.metrics()["events_written"] == 0
    assert writer.metrics()["queue_depth"] == 1


def test_future_record_version_is_rejected_on_write_and_reconstruction():
    store = EventStore(":memory:")
    future = {**record(), "schema_version": 999}
    with pytest.raises(ValueError, match="schema version"):
        store.append_batch([future])
    with store.connection:
        store.connection.execute(
            "INSERT INTO events(received_ms,payload,exchange,symbol,kind) VALUES(?,?,?,?,?)",
            (1000, json.dumps(future), "test", "BTC-USD", "snapshot"),
        )
    with pytest.raises(ValueError, match="schema version"):
        store.reconstruct("test", "BTC-USD")
    with pytest.raises(ValueError, match="schema version"):
        store.replay()
    store.close()


async def test_retired_book_is_freed_and_cancelled_event_cannot_recreate_it():
    engine = Engine(Settings(db=":memory:"), [])
    engine.ingest(snapshot())
    future = await engine.enqueue(snapshot(sequence=2))
    future.cancel()
    engine._retire(("test", "BTC-USD"))
    assert not engine.books and not engine._published and not engine._tokens
    await engine.start()
    await engine.ingress.join()
    assert ("test", "BTC-USD") not in engine.books
    assert engine.snapshot()["ingress"]["rejected_events"] == 1
    await engine.close()


async def test_historical_read_does_not_hold_writer_lock(tmp_path, monkeypatch):
    store = EventStore(str(tmp_path / "history.db"))
    store.append(snapshot())
    entered, release = threading.Event(), threading.Event()
    from quantaris.persistence import OrderBook

    original = OrderBook.apply

    def delayed(book, event):
        entered.set()
        assert release.wait(2)
        return original(book, event)

    monkeypatch.setattr(OrderBook, "apply", delayed)
    reading = asyncio.create_task(asyncio.to_thread(store.reconstruct, "test", "BTC-USD"))
    assert await asyncio.to_thread(entered.wait, 2)
    try:
        await asyncio.wait_for(asyncio.to_thread(store.append, snapshot(sequence=2)), timeout=0.5)
    finally:
        release.set()
    result = await reading
    assert result["sequence"] == 1  # consistent independent WAL read snapshot
    assert store.reconstruct("test", "BTC-USD")["sequence"] == 2
    store.close()


async def test_adapter_close_failure_still_cleans_history_and_remaining_adapters():
    from unittest.mock import AsyncMock

    first = type("Adapter", (), {"exchange": "bad", "close": AsyncMock(side_effect=OSError("injected"))})()
    second = type("Adapter", (), {"exchange": "good", "close": AsyncMock()})()
    engine = Engine(Settings(db=":memory:"), [first, second])
    engine.ingest(snapshot())
    with pytest.raises(ExceptionGroup):
        await engine.close()
    second.close.assert_awaited_once()
    assert not engine.writer._thread.is_alive()
    with pytest.raises(sqlite3.ProgrammingError):
        engine.store.replay()


async def test_catalog_refresh_cannot_publish_stale_discovery(monkeypatch):
    from quantaris.adapters.base import Market
    import quantaris.runtime as runtime

    original = runtime.build_catalog
    entered, release = threading.Event(), threading.Event()
    calls = 0

    def slow(markets, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            entered.set()
            assert release.wait(2)
        return original(markets, **kwargs)

    engine = Engine(Settings(db=":memory:"), [])
    engine.markets = [Market("coinbase", "ADA-USD", "ADA", "USD")]
    monkeypatch.setattr(runtime, "build_catalog", slow)
    first = asyncio.create_task(engine._refresh_catalog())
    assert await asyncio.to_thread(entered.wait, 2)
    engine.markets.append(Market("kraken", "ADA-USD", "ADA", "USD"))
    engine._market_revision += 1
    second = asyncio.create_task(engine._refresh_catalog())
    release.set()
    await asyncio.gather(first, second)
    assert engine.catalog_view()["counts"]["discovered"] == 2
    assert engine.catalog_view()["overlaps"][0]["count"] == 2
    await engine.close()


async def test_quiet_stream_final_delta_is_published_without_another_market_event():
    engine = Engine(Settings(db=":memory:"), [])
    await engine.start()
    await engine.submit(snapshot(received_time_ms=now_ms()))
    await engine.submit(
        snapshot(
            kind="delta",
            sequence=2,
            previous_sequence=1,
            bids=[("100.015", "0.1")],
            asks=[],
            received_time_ms=now_ms(),
        )
    )
    published = asyncio.Event()
    loop = asyncio.get_running_loop()
    original_publish = engine._publish_dirty

    def observe_publication():
        original_publish()
        if engine.snapshot()["books"][0]["bids"][0][0] == "100.015":
            loop.call_soon_threadsafe(published.set)

    engine._publish_dirty = observe_publication
    await asyncio.wait_for(published.wait(), timeout=1)
    assert engine.snapshot()["books"][0]["bids"][0][0] == "100.015"
    assert engine.snapshot()["books"][0]["sequence"] == 2
    await engine.close()


async def test_history_backpressure_pauses_producer_without_blocking_event_loop_or_dropping():
    engine = Engine(Settings(db=":memory:", history_queue_size=4), [])
    await engine.start()
    original = engine.store.append_batch
    entered, release = threading.Event(), threading.Event()

    def delayed(records):
        entered.set()
        assert release.wait(2)
        original(records)

    engine.store.append_batch = delayed
    await engine.submit(snapshot(received_time_ms=now_ms()))
    assert await asyncio.to_thread(entered.wait, 2)
    await engine.submit(snapshot(kind="delta", sequence=2, previous_sequence=1, received_time_ms=now_ms()))
    third = asyncio.create_task(
        engine.submit(snapshot(kind="delta", sequence=3, previous_sequence=2, received_time_ms=now_ms()))
    )
    await asyncio.sleep(0.02)
    assert not third.done()
    assert engine.snapshot()["ingress"]["backpressure_waits"] > 0
    assert engine.snapshot()["persistence"]["rejected_events"] == 0
    release.set()
    assert await asyncio.wait_for(third, 2) is True
    await asyncio.to_thread(engine.writer.flush)
    assert engine.store.reconstruct("test", "BTC-USD")["sequence"] == 3
    await engine.close()


def test_event_cursor_never_reuses_expired_id_across_prune_and_restart(tmp_path):
    path = str(tmp_path / "cursor.db")
    store = EventStore(path)
    store.append(snapshot())
    first = store.replay()[0]["event_id"]
    assert store.prune(2000) == 1
    store.close()
    store = EventStore(path)
    store.append(snapshot(received_time_ms=3000))
    new = store.replay(after_id=first)
    assert len(new) == 1 and new[0]["event_id"] > first
    store.close()
