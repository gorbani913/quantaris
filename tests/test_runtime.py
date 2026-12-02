import asyncio
from dataclasses import replace
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient
import pytest

from quantaris.api import create_app
from quantaris.config import Settings
from quantaris.engine import Engine, now_ms
from quantaris.storage import EventStore
from test_domain import snapshot


@pytest.mark.parametrize(
    "kwargs",
    [
        {"mode": "LIVE_TRADING"},
        {"mode": "PAPER_TRADING"},
        {"host": "0.0.0.0"},
        {"source": "live"},
        {"stale_ms": 0},
        {"port": 0},
        {"retention_days": 0},
        {"retention_days": 31},
        {"db": "data.txt"},
    ],
)
def test_config_fail_closed(kwargs):
    with pytest.raises(ValueError):
        Settings(**kwargs)


def test_environment_mode_cannot_enable_orders(monkeypatch):
    monkeypatch.setenv("QUANTARIS_MODE", "LIVE_TRADING")
    with pytest.raises(ValueError):
        Settings.from_env()


def test_persistence_restart_retention_and_bounds(tmp_path):
    path = str(tmp_path / "events.db")
    store = EventStore(path)
    store.append(snapshot())
    store.append(snapshot(sequence=2, received_time_ms=2000))
    store.close()
    restored = EventStore(path)
    assert [row["sequence"] for row in restored.replay()] == [1, 2]
    # Retention now preserves the last baseline before the cutoff and every
    # subsequent event, so history remains reconstructable across the boundary.
    assert restored.prune(1500) == 0
    assert len(restored.replay()) == 2
    assert restored.reconstruct("test", "BTC-USD")["sequence"] == 2
    assert restored.prune(2500) == 2
    with pytest.raises(ValueError):
        restored.replay(limit=10001)
    restored.close()


def test_read_only_api_contract_and_dashboard():
    with TestClient(create_app(Settings(source="fixture", db=":memory:"))) as client:
        assert client.get("/healthz").json()["live_trading_enabled"] is False
        data = client.get("/api/v1/status").json()
        assert data["mode"] == "MARKET_DATA_ONLY"
        assert data["source"] == "fixture"
        assert data["books"][0]["bids"][0][0] == "60000.00"
        assert data["alerts"][0].startswith("SYNTHETIC")
        assert client.get("/api/v1/markets").json()[0]["symbol"] == "BTC-USD"
        assert client.get("/api/v1/events").json()
        assert client.get("/api/v1/events?limit=10001").status_code == 422
        assert "quantaris_live_trading_enabled 0" in client.get("/metrics").text
        for path in ("/orders", "/api/v1/orders", "/api/v1/withdrawals"):
            assert client.post(path, json={"amount": "1"}).status_code == 404
        assert client.post("/api/v1/status").status_code == 405
        spec = client.get("/openapi.json").json()
        assert all(set(methods) <= {"get"} for methods in spec["paths"].values())
        root = client.get("/")
        assert root.status_code == 200
        assert "script-src 'self'" in root.headers["content-security-policy"]
        assert client.get("/healthz", headers={"Host": "evil.example"}).status_code == 400


async def test_engine_disconnect_reconnect_and_cancel():
    class Adapter:
        exchange = "test"

        def __init__(self):
            self.discover = AsyncMock(side_effect=ConnectionError("private text must not leak"))
            self.close = AsyncMock()

    adapter = Adapter()
    engine = Engine(Settings(db=":memory:"), [adapter])
    engine.ingest(snapshot(received_time_ms=now_ms()))
    await engine.start()
    await asyncio.sleep(0.02)
    assert engine.states["test"]["status"] == "disconnected"
    assert engine.states["test"]["error"] == "ConnectionError"
    assert not engine.books[("test", "BTC-USD")].valid
    assert engine.states["test"]["reconnects"] == 1
    await engine.close()
    adapter.close.assert_awaited_once()


async def test_stale_book_and_duplicate_does_not_refresh():
    engine = Engine(Settings(db=":memory:"), [])
    event = snapshot(received_time_ms=now_ms() - 6000)
    engine.ingest(event)
    engine.ingest(replace(event, kind="delta", sequence=1, received_time_ms=now_ms()))
    assert engine.snapshot()["books"][0]["stale"]
    assert engine.snapshot()["exchanges"][0]["status"] == "stale"
    assert len(engine.store.replay()) == 1
    await engine.close()


@pytest.mark.parametrize("close_fails", [False, True])
async def test_iterator_without_close_or_failed_close_still_reconnects(close_fails):
    second_stream = asyncio.Event()

    class Stream:
        def __init__(self):
            self.sent = False

        def __aiter__(self):
            return self

        async def __anext__(self):
            if self.sent:
                raise ConnectionError("injected disconnected public stream")
            self.sent = True
            return snapshot(received_time_ms=now_ms())

    class WithFailedClose(Stream):
        async def aclose(self):
            raise OSError("injected close failure")

    class Adapter:
        exchange = "test"
        calls = 0

        def stream(self, symbol):
            self.calls += 1
            if self.calls >= 2:
                second_stream.set()
            return WithFailedClose() if close_fails else Stream()

    engine = Engine(Settings(db=":memory:"), [])
    await engine.start()
    adapter = Adapter()
    task = asyncio.create_task(engine._collect_market(adapter, "BTC-USD"))
    try:
        await asyncio.wait_for(second_stream.wait(), timeout=5)
        assert adapter.calls >= 2
        assert not task.done()
        assert engine.states["test"]["reconnects"] >= 1
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        await engine.close()


async def test_optional_ticker_failure_does_not_prevent_public_book_startup():
    from quantaris.adapters.base import Market

    engine = Engine(Settings(db=":memory:"), [])
    await engine.start()
    engine.markets = [Market("test", "BTC-USD", "BTC", "USD")]
    received = asyncio.Event()
    mark = engine._mark

    def observed(event):
        mark(event)
        received.set()

    engine._mark = observed

    class Adapter:
        exchange = "test"
        ticker = AsyncMock(side_effect=OSError("optional public metadata unavailable"))

        async def stream(self, symbol):
            yield snapshot(received_time_ms=now_ms())
            await asyncio.Event().wait()

    adapter = Adapter()
    task = asyncio.create_task(engine._collect_market(adapter, "BTC-USD"))
    try:
        await asyncio.wait_for(received.wait(), 2)
        assert engine.snapshot()["books"][0]["valid"]
        assert engine.states["test"]["metadata_errors"] == 1
        adapter.ticker.assert_awaited_once_with("BTC-USD")
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        await engine.close()


async def test_selected_ticker_enrichment_is_rate_bounded_and_preserves_unknown_values():
    import time
    from quantaris.adapters.base import Market, Ticker

    engine = Engine(Settings(db=":memory:"), [])
    engine.markets = [Market("coinbase", f"{base}-USD", base, "USD") for base in ("ADA", "DOGE", "LTC")]
    calls = []

    class Adapter:
        exchange = "coinbase"

        async def ticker(self, symbol):
            calls.append(time.monotonic())
            return Ticker(self.exchange, symbol, volume_24h_quote="123.00000001")

    await asyncio.gather(
        *(engine._enrich_selected(Adapter(), market.symbol) for market in list(engine.markets))
    )
    assert len(calls) == 3
    assert all(b - a >= 0.49 for a, b in zip(calls, calls[1:], strict=False))
    assert all(
        market.volume_24h_quote == "123.00000001" and market.volume_24h_base is None
        for market in engine.markets
    )
    await engine.close()
