"""Bounded durable public-event history, additive migrations and isolated batch writes."""

from __future__ import annotations

from collections.abc import Iterable
from contextlib import contextmanager
from dataclasses import asdict, fields
import json
from pathlib import Path
import queue
import shutil
import sqlite3
import threading
import time
from typing import Any, Protocol, Iterator, Callable

from .adapters.base import BookEvent
from .domain import OrderBook

Record = dict[str, Any]
_EVENT_FIELDS = {item.name for item in fields(BookEvent)}


class StorageCapacityError(OSError):
    """Configured capacity threshold was reached; history must not silently drop data."""


class PersistenceBackpressure(RuntimeError):
    """Bounded history queue cannot accept another event; resynchronization is required."""


class HistoryStore(Protocol):
    def append_batch(self, records: list[Record]) -> None: ...
    def replay(self, since_ms: int = 0, limit: int = 1000, after_id: int = 0) -> list[Record]: ...
    def prune(self, cutoff_ms: int) -> int: ...
    def close(self) -> None: ...


class EventStore:
    SCHEMA_VERSION = 3

    def __init__(self, path: str, min_free_bytes: int = 256 * 1024**2, max_bytes: int = 5 * 1024**3) -> None:
        self.path = path
        self.min_free_bytes, self.max_bytes = min_free_bytes, max_bytes
        self._lock = threading.RLock()
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, check_same_thread=False, timeout=2)
        try:
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.connection.execute("PRAGMA synchronous=FULL")
            self.connection.execute("PRAGMA busy_timeout=2000")
            version = self.connection.execute("PRAGMA user_version").fetchone()[0]
            if version > self.SCHEMA_VERSION:
                raise ValueError("database schema is newer than this application")
            self._migrate()
            if self.connection.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("database integrity check failed")
        except Exception:
            self.connection.close()
            raise

    def _migrate(self) -> None:
        # Additive and transactional: preserve the original events table and payloads.
        with self._lock:
            self.connection.execute("BEGIN IMMEDIATE")
            try:
                self.connection.execute(
                    "CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, received_ms INTEGER NOT NULL, payload TEXT NOT NULL)"
                )
                columns = {row[1] for row in self.connection.execute("PRAGMA table_info(events)")}
                for name in ("exchange", "symbol", "kind"):
                    if name not in columns:
                        self.connection.execute(f"ALTER TABLE events ADD COLUMN {name} TEXT")
                while True:
                    rows = self.connection.execute(
                        "SELECT id,payload FROM events WHERE exchange IS NULL LIMIT 500"
                    ).fetchall()
                    if not rows:
                        break
                    updates = []
                    for identifier, encoded in rows:
                        record = json.loads(encoded)
                        updates.append((record["exchange"], record["symbol"], record["kind"], identifier))
                    self.connection.executemany(
                        "UPDATE events SET exchange=?,symbol=?,kind=? WHERE id=?", updates
                    )
                self.connection.execute("CREATE INDEX IF NOT EXISTS event_time ON events(received_ms)")
                self.connection.execute(
                    "CREATE INDEX IF NOT EXISTS event_stream ON events(exchange,symbol,id)"
                )
                self.connection.execute(
                    "CREATE INDEX IF NOT EXISTS event_snapshot ON events(exchange,symbol,kind,received_ms)"
                )
                self.connection.execute(
                    "CREATE TABLE IF NOT EXISTS history_counters (name TEXT PRIMARY KEY,value INTEGER NOT NULL)"
                )
                maximum = self.connection.execute("SELECT COALESCE(MAX(id),0) FROM events").fetchone()[0]
                self.connection.execute(
                    "INSERT INTO history_counters(name,value) VALUES('event_id',?) ON CONFLICT(name) DO UPDATE SET value=MAX(history_counters.value,excluded.value)",
                    (maximum,),
                )
                self.connection.execute("PRAGMA user_version=3")
                self.connection.commit()
            except Exception:
                self.connection.rollback()
                raise

    def capacity(self) -> Record:
        if self.path == ":memory:":
            return {"storage_bytes": 0, "disk_free_bytes": None, "max_bytes": self.max_bytes}
        path = Path(self.path)
        size = sum(item.stat().st_size for item in path.parent.glob(path.name + "*") if item.is_file())
        free = shutil.disk_usage(path.parent).free
        return {"storage_bytes": size, "disk_free_bytes": free, "max_bytes": self.max_bytes}

    def _check_capacity(self, estimated_bytes: int) -> None:
        if self.path == ":memory:":
            return
        state = self.capacity()
        if state["disk_free_bytes"] - estimated_bytes < self.min_free_bytes:
            raise StorageCapacityError("disk free-space safety threshold reached")
        if state["storage_bytes"] + estimated_bytes > self.max_bytes:
            raise StorageCapacityError("configured history size budget reached")

    @contextmanager
    def _reader(self) -> Iterator[sqlite3.Connection]:
        if self.path == ":memory:":
            # Test-only memory databases cannot open a second file connection.
            with self._lock:
                yield self.connection
            return
        reader = sqlite3.connect(Path(self.path).resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
        try:
            reader.execute("PRAGMA query_only=ON")
            reader.execute("BEGIN")
            yield reader
        finally:
            reader.close()

    @staticmethod
    def _validate_version(record: Record) -> None:
        version = record.get("schema_version", 1)  # original pre-versioned legacy events
        if type(version) is not int or version not in (1, 2):
            raise ValueError("unsupported event schema version")

    def append(self, event: BookEvent) -> None:
        self.append_batch([{"schema_version": 2, **asdict(event)}])

    def append_batch(self, records: list[Record]) -> None:
        for record in records:
            self._validate_version(record)
        rows = [
            (
                record["received_time_ms"],
                json.dumps(record, separators=(",", ":")),
                record["exchange"],
                record["symbol"],
                record["kind"],
            )
            for record in records
        ]
        with self._lock:
            self._check_capacity(sum(len(row[1]) for row in rows) * 2 + 16384)
            with self.connection:
                self.connection.execute("UPDATE history_counters SET value=value WHERE name='event_id'")
                last = self.connection.execute(
                    "SELECT value FROM history_counters WHERE name='event_id'"
                ).fetchone()[0]
                self.connection.executemany(
                    "INSERT INTO events(id,received_ms,payload,exchange,symbol,kind) VALUES (?,?,?,?,?,?)",
                    [(last + index + 1, *row) for index, row in enumerate(rows)],
                )
                self.connection.execute(
                    "UPDATE history_counters SET value=? WHERE name='event_id'", (last + len(rows),)
                )

    def replay(self, since_ms: int = 0, limit: int = 1000, after_id: int = 0) -> list[Record]:
        if not 1 <= limit <= 10000 or since_ms < 0 or after_id < 0:
            raise ValueError("replay bounds out of range")
        result: list[Record] = []
        byte_count = 0
        with self._reader() as reader:
            rows = reader.execute(
                "SELECT id,payload FROM events WHERE received_ms>=? AND id>? ORDER BY id LIMIT ?",
                (since_ms, after_id, limit),
            )
            for identifier, encoded in rows:
                byte_count += len(encoded)
                if byte_count > 32 * 1024**2:
                    if not result:
                        raise ValueError("history record exceeds query byte budget")
                    break
                record = json.loads(encoded)
                self._validate_version(record)
                result.append({**record, "event_id": identifier})
        return result

    def prune(self, cutoff_ms: int) -> int:
        """Keep a baseline and every following event, including a bounded retention anchor."""
        removed = 0
        with self._lock, self.connection:
            streams = self.connection.execute(
                "SELECT exchange,symbol,MAX(received_ms) FROM events GROUP BY exchange,symbol"
            ).fetchall()
            for exchange, symbol, latest in streams:
                if latest < cutoff_ms:
                    removed += self.connection.execute(
                        "DELETE FROM events WHERE exchange=? AND symbol=?", (exchange, symbol)
                    ).rowcount
                    continue
                anchor = self.connection.execute(
                    "SELECT MAX(id) FROM events WHERE exchange=? AND symbol=? AND kind='snapshot' AND received_ms<=?",
                    (exchange, symbol, cutoff_ms),
                ).fetchone()[0]
                if anchor is not None:
                    removed += self.connection.execute(
                        "DELETE FROM events WHERE exchange=? AND symbol=? AND id<?",
                        (exchange, symbol, anchor),
                    ).rowcount
        return removed

    def reconstruct(self, exchange: str, symbol: str, at_ms: int | None = None) -> Record:
        end = at_ms if at_ms is not None else 2**63 - 1
        with self._reader() as reader:
            anchor = reader.execute(
                "SELECT MAX(id) FROM events WHERE exchange=? AND symbol=? AND kind='snapshot' AND received_ms<=?",
                (exchange, symbol, end),
            ).fetchone()[0]
            if anchor is None:
                raise ValueError("no reconstructable snapshot in retained history")
            book = OrderBook(exchange, symbol)
            cursor = reader.execute(
                "SELECT payload FROM events WHERE exchange=? AND symbol=? AND id>=? AND received_ms<=? ORDER BY id",
                (exchange, symbol, anchor, end),
            )
            deadline = time.monotonic() + 5
            processed = 0
            for (encoded,) in cursor:
                processed += 1
                if processed > 100000 or time.monotonic() > deadline:
                    raise ValueError("reconstruction work budget exceeded; use a newer checkpoint")
                record = json.loads(encoded)
                self._validate_version(record)
                book.apply(BookEvent(**{key: value for key, value in record.items() if key in _EVENT_FIELDS}))
        result = book.view(time.time_ns() // 1_000_000, 0)
        result.update({"historical": True, "stale": True, "as_of_received_ms": book.received_time_ms})
        return result

    def backup(self, destination: str) -> None:
        target = Path(destination)
        if target.exists():
            raise FileExistsError("backup destination already exists")
        target.parent.mkdir(parents=True, exist_ok=True)
        output = sqlite3.connect(str(target))
        try:
            with self._reader() as reader:
                reader.backup(output, pages=128, sleep=0.01)
            if output.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("backup integrity check failed")
        finally:
            output.close()

    @staticmethod
    def restore(source: str, destination: str) -> None:
        if Path(destination).exists():
            raise FileExistsError("restore destination already exists")
        reader = sqlite3.connect(Path(source).resolve(strict=True).as_uri() + "?mode=ro", uri=True)
        try:
            if reader.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("restore source integrity check failed")
            Path(destination).parent.mkdir(parents=True, exist_ok=True)
            output = sqlite3.connect(destination)
            try:
                reader.backup(output)
            finally:
                output.close()
        finally:
            reader.close()

    def close(self) -> None:
        with self._lock:
            self.connection.close()


class BatchWriter:
    """Database work never executes on the receive loop or book-processing worker."""

    def __init__(
        self,
        store: HistoryStore,
        max_events: int = 4096,
        max_queue_bytes: int = 64 * 1024**2,
        batch_size: int = 128,
        flush_seconds: float = 0.02,
    ) -> None:
        self.store = store
        self._queue: queue.Queue[tuple[Record, int, int]] = queue.Queue(max_events)
        self.max_queue_bytes, self.batch_size = max_queue_bytes, batch_size
        self.flush_seconds = flush_seconds
        self._condition = threading.Condition()
        self._stop = threading.Event()
        self._pending = 0
        self._pending_bytes = 0
        self._max_depth = 0
        self._persisted = 0
        self._batches = 0
        self._rejected = 0
        self._error: str | None = None
        self._latency_ms: list[float] = []
        self.committed_tokens: dict[tuple[str, str], int] = {}
        self._capacity_notifier: Callable[[], None] | None = None
        self._thread = threading.Thread(target=self._run, name="quantaris-history", daemon=True)
        self._thread.start()

    @property
    def error(self) -> str | None:
        with self._condition:
            return self._error

    def set_capacity_notifier(self, notify: Callable[[], None]) -> None:
        self._capacity_notifier = notify

    def backlog(self) -> tuple[int, int, str | None]:
        with self._condition:
            return self._pending, self._pending_bytes, self._error

    def submit(self, records: Iterable[tuple[Record, int]]) -> None:
        for record, token in records:
            size = len(json.dumps(record, separators=(",", ":")).encode("utf-8"))
            with self._condition:
                if self._stop.is_set() or self._error or self._pending_bytes + size > self.max_queue_bytes:
                    self._rejected += 1
                    raise PersistenceBackpressure(
                        self._error or "history byte budget exhausted or writer closed"
                    )
                try:
                    self._queue.put_nowait((record, token, size))
                except queue.Full as exc:
                    self._rejected += 1
                    raise PersistenceBackpressure("history event queue exhausted") from exc
                self._pending += 1
                self._pending_bytes += size
                self._max_depth = max(self._max_depth, self._pending)

    def _run(self) -> None:
        while not self._stop.is_set() or not self._queue.empty():
            try:
                batch = [self._queue.get(timeout=self.flush_seconds)]
            except queue.Empty:
                continue
            deadline = time.monotonic() + self.flush_seconds
            while len(batch) < self.batch_size:
                try:
                    batch.append(self._queue.get(timeout=max(0, deadline - time.monotonic())))
                except queue.Empty:
                    break
            while True:
                start = time.perf_counter_ns()
                try:
                    self.store.append_batch([item[0] for item in batch])
                    with self._condition:
                        for record, token, size in batch:
                            self.committed_tokens[(record["exchange"], record["symbol"])] = token
                            self._pending -= 1
                            self._pending_bytes -= size
                            self._persisted += 1
                        self._batches += 1
                        self._error = None
                        self._latency_ms.append((time.perf_counter_ns() - start) / 1_000_000)
                        self._latency_ms = self._latency_ms[-2048:]
                        self._condition.notify_all()
                    if self._capacity_notifier:
                        self._capacity_notifier()
                    break
                except Exception as exc:
                    with self._condition:
                        self._error = type(exc).__name__
                        self._condition.notify_all()
                    if self._capacity_notifier:
                        self._capacity_notifier()
                    if self._stop.wait(0.25):
                        return  # nonzero pending/error remains visible; no false durable acknowledgement

    def flush(self, timeout: float = 10) -> None:
        deadline = time.monotonic() + timeout
        with self._condition:
            while self._pending:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or self._error:
                    raise PersistenceBackpressure(self._error or "history flush deadline exceeded")
                self._condition.wait(remaining)

    def metrics(self) -> Record:
        with self._condition:
            samples = sorted(self._latency_ms)
            return {
                "queue_depth": self._pending,
                "queue_bytes": self._pending_bytes,
                "queue_high_water": self._max_depth,
                "events_written": self._persisted,
                "batches_written": self._batches,
                "rejected_events": self._rejected,
                "error": self._error,
                "dropped_events": self._rejected,
                "latency": {
                    f"p{int(p * 100)}_ms": samples[min(len(samples) - 1, int((len(samples) - 1) * p))]
                    if samples
                    else None
                    for p in (0.5, 0.95, 0.99)
                },
            }

    def close(self) -> None:
        self._stop.set()
        self._thread.join(timeout=10)
        if self._thread.is_alive():
            raise TimeoutError("history worker did not stop safely")
        with self._condition:
            if self._pending or self._error:
                raise PersistenceBackpressure(
                    "history shutdown has uncommitted accepted records: " + (self._error or "pending events")
                )
