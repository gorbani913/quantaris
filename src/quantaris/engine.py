"""Async collectors isolate exchanges; disconnects invalidate books before recovery."""
import asyncio
from collections import deque
from dataclasses import asdict
import logging
import random
import time

from .adapters.base import BookEvent, Market
from .config import Settings
from .domain import OrderBook
from .storage import EventStore

logger = logging.getLogger("quantaris")


def now_ms() -> int:
    return time.time_ns() // 1_000_000


class Engine:
    def __init__(self, settings: Settings, adapters=None):
        self.settings = settings
        self.store = EventStore(settings.db)
        self.started_at_ms = now_ms()
        self.markets: list[Market] = []
        self.books: dict[tuple[str, str], OrderBook] = {}
        self.states: dict[str, dict] = {}
        self.processing_ms: deque[float] = deque(maxlen=2048)
        self.exchange_processing: dict[str, deque] = {}
        self.last_prune_ms = self.started_at_ms
        self.tasks: list[asyncio.Task] = []
        self.adapters = adapters

    async def start(self):
        self.store.prune(now_ms() - self.settings.retention_days * 86400000)
        if self.settings.source == "fixture":
            self.tasks.append(asyncio.create_task(self._fixture()))
            return
        if self.adapters is None:
            from .adapters import CoinbaseAdapter, BinanceUSAdapter, BitrueAdapter
            self.adapters = [CoinbaseAdapter(), BinanceUSAdapter(), BitrueAdapter()]
        for adapter in self.adapters:
            self.tasks.append(asyncio.create_task(self.collect(adapter)))

    def state(self, exchange: str):
        return self.states.setdefault(exchange, {
            "exchange": exchange, "status": "connecting", "markets_count": 0,
            "messages": 0, "errors": 0, "reconnects": 0,
            "rest_latency_ms": None, "ws_connect_latency_ms": None,
            "last_message_ms": None, "error": None,
        })

    def ingest(self, event):
        start = time.perf_counter_ns()
        book = self.books.setdefault((event.exchange, event.symbol), OrderBook(event.exchange, event.symbol))
        if book.apply(event):
            try:
                self.store.append(event)
            except Exception:
                book.invalidate("persistence failure")
                raise
            state = self.state(event.exchange)
            state["messages"] += 1
            state["last_message_ms"] = event.received_time_ms
            state["status"], state["error"] = "connected", None
        elapsed = (time.perf_counter_ns() - start) / 1_000_000
        self.processing_ms.append(elapsed)
        self.exchange_processing.setdefault(event.exchange, deque(maxlen=2048)).append(elapsed)
        if now_ms() - self.last_prune_ms >= 60000:
            self.store.prune(now_ms() - self.settings.retention_days * 86400000)
            self.last_prune_ms = now_ms()

    async def collect(self, adapter):
        state = self.state(adapter.exchange)
        failures = 0
        while True:
            try:
                start = time.perf_counter_ns()
                markets = await adapter.discover()
                state["rest_latency_ms"] = (time.perf_counter_ns() - start) / 1_000_000
                self.markets = [m for m in self.markets if m.exchange != adapter.exchange] + markets
                state["markets_count"] = len(markets)
                selected = next((m for symbol in ("BTC-USD", "BTC-USDT") for m in markets
                                 if m.symbol == symbol and m.status == "online"), None)
                if selected is None:
                    raise ValueError("no supported online BTC-USD or BTC-USDT market")
                state["status"] = "connecting"
                stream = adapter.stream(selected.symbol)
                try:
                    while True:
                        event = await asyncio.wait_for(anext(stream), timeout=max(15, self.settings.stale_ms / 1000 * 3))
                        self.ingest(event)
                        state["ws_connect_latency_ms"] = getattr(adapter, "ws_connect_latency_ms", None)
                        failures = 0
                finally:
                    await stream.aclose()
                raise ConnectionError("public stream ended")
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                state["errors"] += 1
                # Logs contain exception type only; URLs/payloads may contain unsafe text.
                state["error"] = type(exc).__name__
                restricted = type(exc).__name__ in {"RestrictedExchange", "RestrictedExchangeError", "ExchangeRestrictedError"}
                state["status"] = "restricted" if restricted else "disconnected"
                for (exchange, _), book in self.books.items():
                    if exchange == adapter.exchange and book.valid:
                        book.invalidate("exchange disconnected")
                logger.warning("collector_failure", extra={"exchange": adapter.exchange, "error_type": type(exc).__name__})
                if restricted:
                    return
                failures += 1
                state["reconnects"] += 1
                delay = max(min(60, 2 ** min(failures, 6)), getattr(exc, "retry_after", 0))
                await asyncio.sleep(delay + random.SystemRandom().random())

    async def _fixture(self):
        exchange = "fixture"
        self.markets.append(Market(exchange, "BTC-USD", "BTC", "USD", "0.01", "0.00000001", "online"))
        self.state(exchange)["markets_count"] = 1
        sequence = 0
        while True:
            sequence += 1
            self.ingest(BookEvent(exchange=exchange, symbol="BTC-USD", bids=[("60000.00", "0.50")],
                                  asks=[("60001.00", "0.40")], kind="snapshot", sequence=sequence,
                                  received_time_ms=now_ms()))
            await asyncio.sleep(1)

    def snapshot(self):
        current = now_ms()
        samples = sorted(self.processing_ms)
        def percentile(p):
            return samples[min(len(samples) - 1, int((len(samples) - 1) * p))] if samples else None
        latency = {"p50_ms": percentile(.50), "p95_ms": percentile(.95), "p99_ms": percentile(.99)}
        books = [book.view(current, self.settings.stale_ms) for book in self.books.values()]
        states = []
        for state in self.states.values():
            exchange_samples = sorted(self.exchange_processing.get(state["exchange"], []))
            exchange_latency = {f"p{int(p * 100)}_ms": exchange_samples[min(len(exchange_samples) - 1, int((len(exchange_samples) - 1) * p))] if exchange_samples else None for p in (.5, .95, .99)}
            item = {**state, "latency": exchange_latency, "latency_kind": "internal_processing_including_persistence"}
            age_ms = current - (state["last_message_ms"] or 0)
            if state["status"] == "connected" and (age_ms < 0 or age_ms > self.settings.stale_ms):
                item["status"] = "stale"
            states.append(item)
        alerts = [f"{s['exchange']}: {s['status']}" for s in states if s["status"] != "connected"]
        if self.settings.source == "fixture":
            alerts.insert(0, "SYNTHETIC FIXTURE DATA — no exchange connection")
        return {"mode": self.settings.mode, "live_trading_enabled": False,
                "source": self.settings.source, "stale_ms": self.settings.stale_ms, "started_at_ms": self.started_at_ms,
                "now_ms": current, "exchanges": states, "books": books,
                "alerts": alerts, "processing_latency": latency}

    def market_views(self):
        return [asdict(m) for m in self.markets]

    async def close(self):
        for task in self.tasks:
            task.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
        for adapter in self.adapters or []:
            close = getattr(adapter, "close", None)
            if close:
                await close()
        self.store.close()
