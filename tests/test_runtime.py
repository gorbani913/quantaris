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


@pytest.mark.parametrize("kwargs", [{"mode": "LIVE_TRADING"}, {"mode": "PAPER_TRADING"},
    {"host": "0.0.0.0"}, {"source": "live"}, {"stale_ms": 0}, {"port": 0},
    {"retention_days": 0}, {"retention_days": 31}, {"db": "data.txt"}])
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
    assert restored.prune(1500) == 1
    assert len(restored.replay()) == 1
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
    await asyncio.sleep(.02)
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
