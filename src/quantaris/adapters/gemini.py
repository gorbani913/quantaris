"""Gemini current core public WebSocket protocol; no archived-v2 dependency."""

from __future__ import annotations

import asyncio
import json
import re
import time
from collections.abc import AsyncIterator

from websockets.asyncio.client import connect

from .base import (
    AdapterError,
    BookEvent,
    FeeSchedule,
    Market,
    Ticker,
    TradeEvent,
    decimal_text,
    optional_decimal,
    levels,
    normalized_symbol,
    now_ms,
    validate_symbol,
)
from .http import PublicHTTP


def parse_depth(message: dict, symbol: str, previous: int | None) -> BookEvent | None:
    if message.get("error") or ("status" in message and message["status"] != 200):
        raise AdapterError("Gemini public subscription rejected")
    if message.get("e") != "depthUpdate":
        return None
    if message.get("s") != symbol.replace("-", "").lower():
        raise AdapterError("Gemini depth identity mismatch")
    first, last = message.get("U"), message.get("u")
    if any(type(value) is not int or value < 0 for value in (first, last)) or first > last:
        raise AdapterError("Gemini invalid update range")
    if previous is not None:
        if last <= previous:
            return None
        # Gemini ranges may start at the previous update id (observed and
        # documented inclusive interval), unlike a universal +1 assumption.
        if first > previous + 1:
            raise AdapterError("Gemini sequence gap; reacquire snapshot")
    timestamp = message.get("E")
    if timestamp is not None and (type(timestamp) is not int or timestamp < 0):
        raise AdapterError("Gemini invalid nanosecond timestamp")
    return BookEvent(
        "gemini",
        symbol,
        levels(message["b"]),
        levels(message["a"]),
        "snapshot" if previous is None else "delta",
        last,
        previous,
        timestamp // 1_000_000 if timestamp is not None else None,
        now_ms(),
    )


class GeminiAdapter(PublicHTTP):
    exchange = "gemini"
    capabilities = {
        "discovery": True,
        "order_book": True,
        "incremental_book": True,
        "checksum": False,
        "ticker": True,
        "trade_stream": True,
    }
    fee_schedule = FeeSchedule(
        "0.006",
        "0.012",
        "https://www.gemini.com/fees/activetrader-fee-schedule",
        "2026-12-01",
        "Published September2026 lowest-volume retail API spot tier; no institutional discount",
        limitations="Public0.6%maker/1.2%taker base tier; selected stablecoin pairs differ; not account-specific",
    )

    def __init__(self, client=None):
        super().__init__(client)
        self._catalog: list[Market] = []
        self._catalog_at = 0.0
        self._metadata_lock = asyncio.Lock()
        self._metadata_next = 0.0

    async def _details(self, native: str) -> Market | None:
        if not re.fullmatch(r"[a-z0-9]{2,45}", native):
            raise AdapterError("Gemini invalid native symbol")
        async with self._metadata_lock:
            wait = self._metadata_next - time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            self._metadata_next = time.monotonic() + 0.51
        item = await self.get(f"https://api.gemini.com/v1/symbols/details/{native}")
        if item.get("product_type") != "spot":
            return None
        base, quote = item["base_currency"], item["quote_currency"]
        return Market(
            self.exchange,
            normalized_symbol(base, quote),
            base,
            quote,
            decimal_text(item["quote_increment"]),
            decimal_text(item["tick_size"]),
            "online" if item.get("status") in {"open", "post_only", "limit_only"} else "offline",
            optional_decimal(item.get("min_order_size")),
            None,
            None,
            None,
            base,
            quote,
            native_status=item.get("status"),
            trading_restrictions=() if item.get("status") == "open" else (item.get("status", "unknown"),),
        )

    async def discover(self) -> list[Market]:
        if self._catalog and time.monotonic() - self._catalog_at < 300:
            return list(self._catalog)
        native_symbols = await self.get_list("https://api.gemini.com/v1/symbols")
        if len(native_symbols) > 5000:
            raise AdapterError("Gemini excessive catalog size")
        # One authoritative metadata request per symbol, globally paced <=2/s.
        # Bounded worker count avoids creating thousands of pending HTTP calls.
        results = []
        for offset in range(0, len(native_symbols), 4):
            batch = await asyncio.gather(
                *(self._details(native) for native in native_symbols[offset : offset + 4])
            )
            results.extend(market for market in batch if market is not None)
        self._catalog, self._catalog_at = results, time.monotonic()
        return list(results)

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        validate_symbol(symbol)
        start = time.perf_counter()
        async with connect(
            "wss://ws.gemini.com?snapshot=-1",
            open_timeout=15,
            ping_interval=20,
            ping_timeout=20,
            max_size=16_000_000,
            max_queue=32,
        ) as socket:
            self.ws_connect_latency_ms = (time.perf_counter() - start) * 1000
            await socket.send(
                json.dumps(
                    {
                        "id": "1",
                        "method": "subscribe",
                        "params": [symbol.replace("-", "").lower() + "@depth@100ms"],
                    }
                )
            )
            previous = None
            async for raw in socket:
                event = parse_depth(json.loads(raw), symbol, previous)
                if event is not None:
                    previous = event.sequence
                    yield event

    async def ticker(self, symbol: str) -> Ticker:
        validate_symbol(symbol)
        value = await self.get(f"https://api.gemini.com/v1/pubticker/{symbol.replace('-', '').lower()}")
        volume = value.get("volume", {})
        base, quote = symbol.split("-")
        return Ticker(
            self.exchange,
            symbol,
            optional_decimal(value.get("bid")),
            optional_decimal(value.get("ask")),
            decimal_text(volume[base]) if base in volume else None,
            decimal_text(volume[quote]) if quote in volume else None,
        )

    async def stream_trades(self, symbol: str) -> AsyncIterator[TradeEvent]:
        validate_symbol(symbol)
        native = symbol.replace("-", "").lower()
        async with connect(
            "wss://ws.gemini.com", open_timeout=15, max_size=4_000_000, max_queue=32
        ) as socket:
            await socket.send(json.dumps({"id": "1", "method": "subscribe", "params": [native + "@trade"]}))
            async for raw in socket:
                value = json.loads(raw)
                if value.get("error"):
                    raise AdapterError("Gemini public trade subscription rejected")
                if value.get("s") == native and "t" in value:
                    price, quantity = levels([[value["p"], value["q"]]])[0]
                    yield TradeEvent(
                        self.exchange,
                        symbol,
                        str(value["t"]),
                        price,
                        quantity,
                        "sell" if value["m"] else "buy",
                        value["E"] // 1_000_000,
                    )
