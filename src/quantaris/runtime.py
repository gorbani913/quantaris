"""Bounded public receive pipeline with isolated ordered books and history workers."""

from __future__ import annotations

import asyncio
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, is_dataclass, replace
from decimal import Decimal, localcontext
import logging
import random
import threading
import time
from typing import Any

from .adapters.base import BookEvent, Market
from .catalog import build_catalog
from .config import Settings
from .domain import OrderBook
from .persistence import BatchWriter, EventStore, PersistenceBackpressure

logger = logging.getLogger("quantaris")


def now_ms() -> int:
    return time.time_ns() // 1_000_000


class IngressBackpressure(RuntimeError):
    """A bounded receive budget was reached; reset the affected stream explicitly."""


def depth_metrics(view: dict[str, Any]) -> dict[str, Any]:
    if not view["valid"] or not view["bids"] or not view["asks"]:
        return {}
    with localcontext() as context:
        context.prec = 100
        bids = [(Decimal(p), Decimal(q)) for p, q in view["bids"]]
        asks = [(Decimal(p), Decimal(q)) for p, q in view["asks"]]
        spread = asks[0][0] - bids[0][0]
        result = {
            "spread": spread,
            "spread_bps": spread / asks[0][0] * 10000,
            "bid_depth_quantity": sum((q for _, q in bids), Decimal(0)),
            "ask_depth_quantity": sum((q for _, q in asks), Decimal(0)),
            "bid_depth_notional": sum((p * q for p, q in bids), Decimal(0)),
            "ask_depth_notional": sum((p * q for p, q in asks), Decimal(0)),
        }
        return {
            **{key: format(value, "f") for key, value in result.items()},
            "depth_levels": min(len(bids), len(asks)),
            "depth_scope": "displayed levels only; not an executable sizing calculation",
        }


class Engine:
    def __init__(self, settings: Settings, adapters: list[Any] | None = None):
        self.settings = settings
        self.store = EventStore(settings.db, settings.disk_min_free_bytes, settings.history_max_bytes)
        self.writer = BatchWriter(
            self.store, max_events=settings.history_queue_size, max_queue_bytes=settings.queue_max_bytes
        )
        self.started_at_ms = now_ms()
        self.markets: list[Market] = []
        self.books: dict[tuple[str, str], OrderBook] = {}
        self.states: dict[str, dict[str, Any]] = {}
        self.processing_ms: deque[float] = deque(maxlen=2048)
        self.arrival_ms: deque[float] = deque(maxlen=2048)
        self.exchange_processing: dict[str, deque[float]] = {}
        self.tasks: list[asyncio.Task[Any]] = []
        self.subscriptions: dict[tuple[str, str], asyncio.Task[Any]] = {}
        self.adapters = adapters
        self.ingress: asyncio.Queue[tuple[BookEvent, asyncio.Future[bool], int, int]] = asyncio.Queue(
            settings.ingress_queue_size
        )
        self._ingress_bytes = 0
        self._ingress_high_water = 0
        self._ingress_rejected = 0
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="quantaris-books")
        self._metrics_lock = threading.Lock()
        self._published: dict[tuple[str, str], dict[str, Any]] = {}
        self._published_ns: dict[tuple[str, str], int] = {}
        self._dirty: set[tuple[str, str]] = set()
        self._last_checkpoint: dict[tuple[str, str], float] = {}
        self._tokens: dict[tuple[str, str], int] = {}
        self._counter = 0
        self._closed = False
        self._fixture_ready = asyncio.Event()
        self._history_capacity = asyncio.Event()
        self._backpressure_waits = 0
        self._catalog_lock = asyncio.Lock()
        self._market_revision = 0
        self._metadata_locks: dict[str, asyncio.Lock] = {}
        self._metadata_next: dict[str, float] = {}
        self._catalog: dict[str, Any] = build_catalog([])
        self._inflight: list[tuple[BookEvent, asyncio.Future[bool], int, int]] = []

    def state(self, exchange: str) -> dict[str, Any]:
        return self.states.setdefault(
            exchange,
            {
                "exchange": exchange,
                "status": "connecting",
                "markets_count": 0,
                "messages": 0,
                "errors": 0,
                "reconnects": 0,
                "rest_latency_ms": None,
                "ws_connect_latency_ms": None,
                "last_message_ms": None,
                "error": None,
            },
        )

    async def start(self) -> None:
        loop = asyncio.get_running_loop()

        def notify_capacity() -> None:
            loop.call_soon_threadsafe(self._history_capacity.set)

        self.writer.set_capacity_notifier(notify_capacity)
        await asyncio.to_thread(self.store.prune, now_ms() - self.settings.retention_days * 86400000)
        self.tasks.append(asyncio.create_task(self._consume(), name="book-consumer"))
        self.tasks.append(asyncio.create_task(self._publish_loop(), name="book-publication"))
        self.tasks.append(asyncio.create_task(self._maintenance(), name="history-retention"))
        if self.settings.source == "fixture":
            self.tasks.append(asyncio.create_task(self._fixture(), name="fixture"))
            await asyncio.wait_for(self._fixture_ready.wait(), timeout=10)
            return
        if self.adapters is None:
            from .adapters.registry import PUBLIC_ADAPTERS
            from .adapters import BitrueAdapter

            self.adapters = [factory() for factory in PUBLIC_ADAPTERS.values()] + [BitrueAdapter()]
        for adapter in self.adapters:
            self.tasks.append(asyncio.create_task(self.collect(adapter), name="discover-" + adapter.exchange))
        self.tasks.append(asyncio.create_task(self._select_subscriptions(), name="subscription-policy"))

    async def enqueue(self, event: BookEvent) -> asyncio.Future[bool]:
        if self._closed:
            raise IngressBackpressure("engine is closed")
        if self.ingress.full():
            self._ingress_rejected += 1
            raise IngressBackpressure("ingress event queue exhausted")
        size = 512 + sum(len(p) + len(q) + 96 for side in (event.bids, event.asks) for p, q in side)
        threshold = max(1, self.settings.history_queue_size // 2)
        byte_threshold = max(size, self.settings.queue_max_bytes // 2)
        while True:
            # Clear before observing credits so a commit cannot be lost between
            # the capacity check and the asynchronous wait. No thread is held.
            self._history_capacity.clear()
            pending, byte_count, error = self.writer.backlog()
            if error:
                self._ingress_rejected += 1
                raise PersistenceBackpressure(error)
            outstanding = pending + self.ingress.qsize() + len(self._inflight)
            if outstanding < threshold and byte_count + self._ingress_bytes + size <= byte_threshold:
                break
            self._backpressure_waits += 1
            try:
                await asyncio.wait_for(self._history_capacity.wait(), timeout=1)
            except TimeoutError:
                if self._closed:
                    raise IngressBackpressure("engine closed while awaiting history capacity") from None
        if self._ingress_bytes + size > self.settings.queue_max_bytes:
            self._ingress_rejected += 1
            raise IngressBackpressure("ingress byte budget exhausted")
        future: asyncio.Future[bool] = asyncio.get_running_loop().create_future()
        try:
            self.ingress.put_nowait((event, future, time.perf_counter_ns(), size))
        except asyncio.QueueFull as exc:
            self._ingress_rejected += 1
            raise IngressBackpressure("ingress event queue exhausted") from exc
        self._ingress_bytes += size
        self._ingress_high_water = max(self._ingress_high_water, self.ingress.qsize())
        return future

    async def submit(self, event: BookEvent) -> bool:
        return await (await self.enqueue(event))

    def _process(self, event: BookEvent) -> bool:
        key = event.exchange, event.symbol
        book = self.books.setdefault(key, OrderBook(*key))
        try:
            if self.writer.error:
                raise PersistenceBackpressure(self.writer.error)
            applied = book.apply(event)
            if not applied:
                return False
            self._counter += 1
            token = self._counter
            records = [({"schema_version": 2, **asdict(event)}, token)]
            checkpoint_due = (
                time.monotonic() - self._last_checkpoint.get(key, 0) >= self.settings.checkpoint_seconds
            )
            if event.kind == "delta" and checkpoint_due:
                checkpoint = BookEvent(
                    event.exchange,
                    event.symbol,
                    [(format(p, "f"), format(q, "f")) for p, q in book.bids.items()],
                    [(format(p, "f"), format(q, "f")) for p, q in book.asks.items()],
                    "snapshot",
                    event.sequence,
                    exchange_time_ms=event.exchange_time_ms,
                    received_time_ms=event.received_time_ms,
                )
                records.append(({"schema_version": 2, "checkpoint": True, **asdict(checkpoint)}, token))
            self.writer.submit(records)
            if event.kind == "snapshot" or checkpoint_due:
                self._last_checkpoint[key] = time.monotonic()
            self._tokens[key] = token
            self._dirty.add(key)
            current = time.perf_counter_ns()
            if event.kind == "snapshot" or current - self._published_ns.get(key, 0) >= 100_000_000:
                view = book.view(now_ms(), self.settings.stale_ms)
                view.update(depth_metrics(view))
                self._published[key] = view
                self._published[key]["_durability_token"] = token
                self._published_ns[key] = current
                self._dirty.discard(key)
            return True
        except Exception as exc:
            book.invalidate(type(exc).__name__ if not isinstance(exc, ValueError) else str(exc))
            self._published[key] = book.view(now_ms(), self.settings.stale_ms)
            self._dirty.discard(key)
            raise

    def ingest(self, event: BookEvent) -> bool:
        """Synchronous test/offline compatibility path; network collectors use submit()."""
        applied = self._process(event)
        self.writer.flush()
        if applied:
            self._mark(event)
        return applied

    def _mark(self, event: BookEvent) -> None:
        state = self.state(event.exchange)
        state["messages"] += 1
        state["last_message_ms"] = event.received_time_ms
        state["status"], state["error"] = "connected", None

    def _process_batch(
        self, batch: list[tuple[BookEvent, asyncio.Future[bool], int, int]]
    ) -> list[bool | Exception]:
        results: list[bool | Exception] = []
        for event, future, received_ns, _ in batch:
            start = time.perf_counter_ns()
            try:
                if not self._closed and future.cancelled():
                    self._ingress_rejected += 1
                    raise IngressBackpressure("subscription retired before queued frame processing")
                results.append(self._process(event))
            except Exception as exc:
                results.append(exc)
            with self._metrics_lock:
                elapsed = (time.perf_counter_ns() - start) / 1_000_000
                self.processing_ms.append(elapsed)
                self.arrival_ms.append((time.perf_counter_ns() - received_ns) / 1_000_000)
                self.exchange_processing.setdefault(event.exchange, deque(maxlen=2048)).append(elapsed)
        return results

    async def _consume(self) -> None:
        while True:
            batch = [await self.ingress.get()]
            while len(batch) < 128:
                try:
                    batch.append(self.ingress.get_nowait())
                except asyncio.QueueEmpty:
                    break
            self._inflight = batch
            results = await asyncio.get_running_loop().run_in_executor(
                self._executor, self._process_batch, batch
            )
            for (event, future, _, size), result in zip(batch, results, strict=True):
                self._ingress_bytes -= size
                self.ingress.task_done()
                if not future.done():
                    if isinstance(result, Exception):
                        future.set_exception(result)
                    else:
                        if result:
                            self._mark(event)
                        future.set_result(result)
            self._inflight = []

    def _publish_dirty(self) -> None:
        for key in list(self._dirty):
            book = self.books.get(key)
            if book is not None:
                view = book.view(now_ms(), self.settings.stale_ms)
                view.update(depth_metrics(view))
                view["_durability_token"] = self._tokens.get(key, 0)
                self._published[key] = view
                self._published_ns[key] = time.perf_counter_ns()
            self._dirty.discard(key)

    async def _publish_loop(self) -> None:
        while True:
            await asyncio.sleep(0.1)
            await asyncio.get_running_loop().run_in_executor(self._executor, self._publish_dirty)

    async def collect(self, adapter: Any) -> None:
        state = self.state(adapter.exchange)
        failures = 0
        while True:
            try:
                start = time.perf_counter_ns()
                markets = await adapter.discover()
                state["rest_latency_ms"] = (time.perf_counter_ns() - start) / 1_000_000
                self.markets = [
                    market for market in self.markets if market.exchange != adapter.exchange
                ] + markets
                self._market_revision += 1
                state["markets_count"] = len(markets)
                state["status"] = "discovered" if state["messages"] == 0 else state["status"]
                failures = 0
                await self._refresh_catalog()
                await asyncio.sleep(self.settings.discovery_interval_seconds)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                state["errors"] += 1
                state["error"] = type(exc).__name__
                restricted = type(exc).__name__ == "RestrictedExchange"
                state["status"] = "restricted" if restricted else "disconnected"
                if not any(exchange == adapter.exchange for exchange, _ in self.subscriptions):
                    for key in list(self._published):
                        if key[0] == adapter.exchange:
                            await asyncio.get_running_loop().run_in_executor(
                                self._executor, self._invalidate, key, "exchange disconnected"
                            )
                logger.warning(
                    "discovery_failure",
                    extra={"exchange": adapter.exchange, "error_type": type(exc).__name__},
                )
                if restricted:
                    return
                failures += 1
                state["reconnects"] += 1
                await asyncio.sleep(max(min(60, 2 ** min(failures, 6)), getattr(exc, "retry_after", 0)))

    def _fee_views(self) -> list[dict[str, Any]]:
        result = []
        for adapter in self.adapters or []:
            fee = getattr(adapter, "fee_schedule", None)
            if fee is not None and is_dataclass(fee) and not isinstance(fee, type):
                result.append({"exchange": adapter.exchange, **asdict(fee)})
            else:
                result.append(
                    {
                        "exchange": adapter.exchange,
                        "maker_rate": None,
                        "taker_rate": None,
                        "source_url": None,
                        "verified_at": None,
                        "assumption": "Public fee not established; never assumed zero",
                        "account_specific": False,
                    }
                )
        return result

    async def _refresh_catalog(self) -> None:
        async with self._catalog_lock:
            while True:
                revision = self._market_revision
                active = set(self.subscriptions)
                if self.settings.source == "fixture":
                    active = {(market.exchange, market.symbol) for market in self.markets}
                catalog = await asyncio.to_thread(
                    build_catalog,
                    list(self.markets),
                    max_per_exchange=self.settings.max_markets_per_exchange,
                    preferred_quotes=self.settings.preferred_quotes,
                    min_quote_volume=self.settings.min_quote_volume,
                    max_min_notional=self.settings.max_min_notional,
                    active=active,
                    fees=self._fee_views(),
                )
                if revision == self._market_revision:
                    self._catalog = catalog
                    break

    async def _select_subscriptions(self) -> None:
        while True:
            await self._refresh_catalog()
            planned = {(item["exchange"], item["symbol"]) for item in self._catalog["selection"]["planned"]}
            for key, task in list(self.subscriptions.items()):
                if task.done():
                    if not task.cancelled():
                        task.exception()
                    self.subscriptions.pop(key)
                    state = self.state(key[0])
                    state["errors"] += 1
                    state["error"] = "stream_supervisor_restart"
                    await asyncio.get_running_loop().run_in_executor(
                        self._executor, self._invalidate, key, "stream supervisor restart"
                    )
            for key in set(self.subscriptions) - planned:
                task = self.subscriptions.pop(key)
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
                await asyncio.get_running_loop().run_in_executor(self._executor, self._retire, key)
            by_name = {adapter.exchange: adapter for adapter in self.adapters or []}
            for key in planned - set(self.subscriptions):
                self.subscriptions[key] = asyncio.create_task(
                    self._collect_market(by_name[key[0]], key[1]), name="stream-" + "-".join(key)
                )
            await asyncio.sleep(2)

    def _invalidate(self, key: tuple[str, str], reason: str) -> None:
        if key in self.books:
            book = self.books[key]
            if book.valid:
                book.invalidate(reason)
            self._published[key] = book.view(now_ms(), self.settings.stale_ms)
            self._dirty.discard(key)

    def _retire(self, key: tuple[str, str]) -> None:
        self._dirty.discard(key)
        for mapping in (self.books, self._published, self._published_ns, self._tokens, self._last_checkpoint):
            mapping.pop(key, None)

    async def _collect_market(self, adapter: Any, symbol: str) -> None:
        metadata = asyncio.create_task(
            self._enrich_selected(adapter, symbol), name="ticker-" + adapter.exchange + "-" + symbol
        )
        try:
            await self._run_market(adapter, symbol)
        finally:
            metadata.cancel()
            await asyncio.gather(metadata, return_exceptions=True)

    async def _enrich_selected(self, adapter: Any, symbol: str) -> None:
        ticker_method = getattr(adapter, "ticker", None)
        if ticker_method is None:
            return
        state = self.state(adapter.exchange)
        lock = self._metadata_locks.setdefault(adapter.exchange, asyncio.Lock())
        async with lock:
            delay = self._metadata_next.get(adapter.exchange, 0) - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            try:
                ticker = await asyncio.wait_for(ticker_method(symbol), timeout=15)
                self.markets = [
                    replace(
                        market,
                        volume_24h_base=ticker.volume_24h_base
                        if ticker.volume_24h_base is not None
                        else market.volume_24h_base,
                        volume_24h_quote=ticker.volume_24h_quote
                        if ticker.volume_24h_quote is not None
                        else market.volume_24h_quote,
                    )
                    if market.exchange == adapter.exchange and market.symbol == symbol
                    else market
                    for market in self.markets
                ]
                self._market_revision += 1
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                state["metadata_errors"] = state.get("metadata_errors", 0) + 1
                self._metadata_next[adapter.exchange] = time.monotonic() + max(
                    0.5, getattr(exc, "retry_after", 0)
                )
                logger.warning(
                    "ticker_metadata_failure",
                    extra={"exchange": adapter.exchange, "error_type": type(exc).__name__},
                )
                return
            finally:
                self._metadata_next[adapter.exchange] = max(
                    self._metadata_next.get(adapter.exchange, 0), time.monotonic() + 0.5
                )

    async def _run_market(self, adapter: Any, symbol: str) -> None:
        state = self.state(adapter.exchange)
        failures = 0
        while True:
            stream = adapter.stream(symbol)
            try:
                while True:
                    event = await asyncio.wait_for(
                        anext(stream), timeout=max(30, self.settings.stale_ms / 1000 * 3)
                    )
                    await self.submit(event)
                    state["ws_connect_latency_ms"] = getattr(adapter, "ws_connect_latency_ms", None)
                    failures = 0
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                state["errors"] += 1
                state["reconnects"] += 1
                state["error"] = type(exc).__name__
                state["status"] = "disconnected"
                await asyncio.get_running_loop().run_in_executor(
                    self._executor, self._invalidate, (adapter.exchange, symbol), "stream disconnected"
                )
                failures += 1
                logger.warning(
                    "stream_failure", extra={"exchange": adapter.exchange, "error_type": type(exc).__name__}
                )
                await asyncio.sleep(
                    max(min(60, 2 ** min(failures, 6)), getattr(exc, "retry_after", 0))
                    + random.SystemRandom().random()
                )
            finally:
                close_stream = getattr(stream, "aclose", None)
                if close_stream:
                    try:
                        await close_stream()
                    except asyncio.CancelledError:
                        raise
                    except Exception as exc:
                        state["errors"] += 1
                        logger.warning(
                            "stream_close_failure",
                            extra={"exchange": adapter.exchange, "error_type": type(exc).__name__},
                        )

    async def _maintenance(self) -> None:
        while True:
            await asyncio.sleep(60)
            try:
                await asyncio.to_thread(self.store.prune, now_ms() - self.settings.retention_days * 86400000)
            except Exception as exc:
                logger.warning("retention_failure", extra={"error_type": type(exc).__name__})

    async def _fixture(self) -> None:
        exchange = "fixture"
        self.markets.append(Market(exchange, "BTC-USD", "BTC", "USD", "0.01", "0.00000001", "online"))
        self.state(exchange)["markets_count"] = 1
        await self._refresh_catalog()
        sequence = 0
        while True:
            sequence += 1
            await self.submit(
                BookEvent(
                    exchange,
                    "BTC-USD",
                    [("60000.00", "0.50")],
                    [("60001.00", "0.40")],
                    "snapshot",
                    sequence,
                    received_time_ms=now_ms(),
                )
            )
            await asyncio.to_thread(self.writer.flush)
            self._fixture_ready.set()
            await asyncio.sleep(1)

    @staticmethod
    def _percentiles(values: list[float]) -> dict[str, float | None]:
        samples = sorted(values)
        return {
            f"p{int(p * 100)}_ms": samples[min(len(samples) - 1, int((len(samples) - 1) * p))]
            if samples
            else None
            for p in (0.5, 0.95, 0.99)
        }

    def snapshot(self) -> dict[str, Any]:
        current = now_ms()
        persistence = self.writer.metrics()
        books = []
        for key, value in list(self._published.items()):
            item = {**value}
            token = item.pop("_durability_token", self._tokens.get(key, 0))
            age = current - item["received_time_ms"]
            item["stale"] = not item["valid"] or not 0 <= age <= self.settings.stale_ms
            item["durable"] = bool(token and self.writer.committed_tokens.get(key, 0) >= token)
            if persistence["error"]:
                item.update({"valid": False, "stale": True, "reason": "persistence degraded"})
            books.append(item)
        with self._metrics_lock:
            latency = self._percentiles(list(self.processing_ms))
            ingress_latency = self._percentiles(list(self.arrival_ms))
            exchange_latencies = {
                name: self._percentiles(list(values)) for name, values in self.exchange_processing.items()
            }
        states = []
        for state in list(self.states.values()):
            active = [symbol for exchange, symbol in self.subscriptions if exchange == state["exchange"]]
            item = {
                **state,
                "latency": exchange_latencies.get(state["exchange"], self._percentiles([])),
                "latency_kind": "internal_book_processing_excludes_async_commit",
                "active_markets": active,
                "active_count": len(active),
            }
            venue_books = [book for book in books if book["exchange"] == state["exchange"]]
            fresh = [book for book in venue_books if book["valid"] and not book["stale"]]
            if state["status"] not in {"restricted", "disconnected"} and venue_books:
                item["status"] = "connected" if fresh else "stale"
            if state["status"] == "disconnected" and fresh:
                item["status"] = "degraded"
            states.append(item)
        alerts = [
            f"{item['exchange']}: {item['status']}"
            for item in states
            if item["status"] not in {"connected", "discovered"}
        ]
        if persistence["error"]:
            alerts.append("Historical persistence degraded: " + persistence["error"])
        if self.settings.source == "fixture":
            alerts.insert(0, "SYNTHETIC FIXTURE DATA - no exchange connection")
        return {
            "mode": self.settings.mode,
            "live_trading_enabled": False,
            "source": self.settings.source,
            "stale_ms": self.settings.stale_ms,
            "started_at_ms": self.started_at_ms,
            "now_ms": current,
            "exchanges": states,
            "books": books,
            "alerts": alerts,
            "processing_latency": latency,
            "ingress_latency": ingress_latency,
            "persistence": persistence,
            "ingress": {
                "queue_depth": self.ingress.qsize(),
                "queue_high_water": self._ingress_high_water,
                "queue_bytes": self._ingress_bytes,
                "rejected_events": self._ingress_rejected,
                "backpressure_waits": self._backpressure_waits,
            },
            "catalog": self._catalog["counts"],
        }

    def market_views(self) -> list[dict[str, Any]]:
        return list(self._catalog["markets"])

    def catalog_view(self) -> dict[str, Any]:
        return self._catalog

    async def close(self) -> None:
        self._closed = True
        consumer = next((task for task in self.tasks if task.get_name() == "book-consumer"), None)
        producers = [task for task in [*self.tasks, *self.subscriptions.values()] if task is not consumer]
        for task in producers:
            task.cancel()
        await asyncio.gather(*producers, return_exceptions=True)
        shutdown_error: Exception | None = None
        try:
            await asyncio.wait_for(self.ingress.join(), timeout=10)
        except TimeoutError as exc:
            logger.error("ingress_shutdown_deadline")
            shutdown_error = IngressBackpressure("shutdown could not drain accepted ingress events")
            shutdown_error.__cause__ = exc
        if consumer:
            consumer.cancel()
            await asyncio.gather(consumer, return_exceptions=True)
        await asyncio.to_thread(self._executor.shutdown, wait=True, cancel_futures=True)
        for _, future, _, size in self._inflight:
            if not future.done():
                future.cancel()
            self._ingress_bytes -= size
            self.ingress.task_done()
        self._inflight = []
        while not self.ingress.empty():
            _, future, _, _ = self.ingress.get_nowait()
            if not future.done():
                future.cancel()
            self.ingress.task_done()
        cleanup_errors: list[Exception] = []
        for adapter in self.adapters or []:
            close = getattr(adapter, "close", None)
            if close:
                try:
                    await close()
                except Exception as exc:
                    cleanup_errors.append(exc)
        try:
            await asyncio.to_thread(self.writer.close)
        except Exception as exc:
            cleanup_errors.append(exc)
        finally:
            await asyncio.to_thread(self.store.close)
        if shutdown_error:
            cleanup_errors.append(shutdown_error)
        if cleanup_errors:
            raise ExceptionGroup("Quantaris shutdown did not complete cleanly", cleanup_errors)
