"""Kraken public spot: exact-decimal v2 books with every-message CRC32 checks."""

from __future__ import annotations

import json
import time
import zlib
import hashlib
from collections import deque
from collections.abc import AsyncIterator
from datetime import datetime
from decimal import Decimal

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
    normalized_symbol,
    now_ms,
    validate_symbol,
)
from .http import PublicHTTP

ALIASES = {"XBT": "BTC", "XDG": "DOGE"}


def checksum(bids: dict[str, str], asks: dict[str, str]) -> int:
    parts = []
    for side, reverse in ((asks, False), (bids, True)):
        for price in sorted(side, key=Decimal, reverse=reverse)[:10]:
            parts.extend(value.replace(".", "").lstrip("0") for value in (price, side[price]))
    return zlib.crc32("".join(parts).encode("ascii")) & 0xFFFFFFFF


class KrakenBook:
    def __init__(self, symbol: str, depth: int = 100):
        self.symbol, self.depth = symbol, depth
        self.bids: dict[str, str] = {}
        self.asks: dict[str, str] = {}
        self.initialized = False
        self._last_source_time = None
        self._fingerprints: deque[str] = deque(maxlen=256)
        self._seen: set[str] = set()

    def parse(self, message: dict) -> BookEvent | None:
        if message.get("success") is False:
            raise AdapterError("Kraken public subscription rejected")
        if message.get("channel") != "book":
            return None
        payloads = message.get("data", [])
        if len(payloads) != 1 or payloads[0].get("symbol") != self.symbol.replace("-", "/"):
            raise AdapterError("Kraken book identity mismatch")
        value = payloads[0]
        fingerprint = hashlib.sha256(json.dumps(message, default=str, sort_keys=True).encode()).hexdigest()
        if fingerprint in self._seen:
            return None
        timestamp = value.get("timestamp")
        source_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00")) if timestamp else None
        if source_time is not None:
            if source_time.tzinfo is None:
                raise AdapterError("Kraken source timestamp must include UTC offset")
            if self._last_source_time is not None and source_time < self._last_source_time:
                raise AdapterError("Kraken out-of-order source timestamp")
        snapshot = message.get("type") == "snapshot"
        if snapshot and self.initialized:
            raise AdapterError("Kraken unexpected second snapshot; restart subscription")
        if not snapshot and (message.get("type") != "update" or not self.initialized):
            raise AdapterError("Kraken update before snapshot or unexpected type")
        sides = []
        changes = []
        for old, name, reverse in ((self.bids, "bids", True), (self.asks, "asks", False)):
            side = {} if snapshot else old.copy()
            for level in value.get(name, []):
                price, quantity = decimal_text(level["price"]), decimal_text(level["qty"])
                # Preserve latest lexical precision; numeric price identity avoids
                # duplicate keys for e.g. 1.0 versus 1.00.
                for existing in tuple(side):
                    if existing != price and Decimal(existing) == Decimal(price):
                        del side[existing]
                if Decimal(quantity) == 0:
                    side.pop(price, None)
                else:
                    side[price] = quantity
            side = dict(
                sorted(side.items(), key=lambda item: Decimal(item[0]), reverse=reverse)[: self.depth]
            )
            updates = list(side.items()) if snapshot else [(p, q) for p, q in side.items() if old.get(p) != q]
            if not snapshot:
                updates = [(p, "0") for p in old if p not in side] + updates
            sides.append(side)
            changes.append(updates)
        if type(value.get("checksum")) is not int or checksum(*sides) != value["checksum"]:
            raise AdapterError("Kraken book checksum mismatch; reacquire snapshot")
        if not all(sides) or max(map(Decimal, sides[0])) >= min(map(Decimal, sides[1])):
            raise AdapterError("Kraken empty or crossed book")
        self.bids, self.asks = sides
        self.initialized = True
        if source_time is not None:
            self._last_source_time = source_time
        if len(self._fingerprints) == self._fingerprints.maxlen:
            self._seen.discard(self._fingerprints[0])
        self._fingerprints.append(fingerprint)
        self._seen.add(fingerprint)
        source_ms = int(source_time.timestamp() * 1000) if source_time else None
        return BookEvent(
            "kraken",
            self.symbol,
            changes[0],
            changes[1],
            "snapshot" if snapshot else "delta",
            exchange_time_ms=source_ms,
            received_time_ms=now_ms(),
        )


class KrakenAdapter(PublicHTTP):
    exchange = "kraken"
    capabilities = {
        "discovery": True,
        "order_book": True,
        "incremental_book": True,
        "checksum": True,
        "ticker": True,
        "trade_stream": True,
    }
    fee_schedule = FeeSchedule(
        "0.004",
        "0.008",
        "https://www.kraken.com/pro/fees",
        "2026-12-01",
        "Current published tier1 low-volume spot crypto:0.40%maker/0.80%taker; no discounts",
        limitations="Stablecoin/FX and selected pair schedules differ; public tier only,not account-specific",
    )

    def __init__(self, client=None):
        super().__init__(client)
        self._native: dict[str, str] = {}

    async def discover(self) -> list[Market]:
        payload = await self.get("https://api.kraken.com/0/public/AssetPairs")
        if payload.get("error"):
            raise AdapterError("Kraken public metadata error")
        tickers = await self.get("https://api.kraken.com/0/public/Ticker")
        if tickers.get("error"):
            raise AdapterError("Kraken public ticker error")
        result = []
        for native, item in payload["result"].items():
            wsname = item.get("wsname")
            if not wsname or native.endswith(".d") or len(wsname.split("/")) != 2:
                continue
            raw_base, raw_quote = wsname.split("/")
            base, quote = ALIASES.get(raw_base, raw_base), ALIASES.get(raw_quote, raw_quote)
            try:
                symbol = normalized_symbol(base, quote)
            except AdapterError:
                continue
            self._native[symbol] = native
            stats = tickers.get("result", {}).get(native, {})
            volumes = stats.get("v", [])
            result.append(
                Market(
                    self.exchange,
                    symbol,
                    base,
                    quote,
                    item.get("tick_size") or format(Decimal(10) ** -item["pair_decimals"], "f"),
                    format(Decimal(10) ** -item["lot_decimals"], "f"),
                    "online" if item.get("status") == "online" else "offline",
                    optional_decimal(item.get("ordermin")),
                    optional_decimal(item.get("costmin")),
                    optional_decimal(volumes[1]) if len(volumes) > 1 else None,
                    None,
                    item["base"],
                    item["quote"],
                    native_status=item.get("status"),
                )
            )
        return result

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        validate_symbol(symbol)
        start = time.perf_counter()
        async with connect(
            "wss://ws.kraken.com/v2",
            open_timeout=15,
            ping_interval=20,
            ping_timeout=20,
            max_size=4_000_000,
            max_queue=32,
        ) as socket:
            self.ws_connect_latency_ms = (time.perf_counter() - start) * 1000
            await socket.send(
                json.dumps(
                    {
                        "method": "subscribe",
                        "params": {
                            "channel": "book",
                            "symbol": [symbol.replace("-", "/")],
                            "depth": 100,
                            "snapshot": True,
                        },
                    }
                )
            )
            book = KrakenBook(symbol)
            async for raw in socket:
                event = book.parse(json.loads(raw, parse_float=Decimal))
                if event is not None:
                    yield event

    async def ticker(self, symbol: str) -> Ticker:
        validate_symbol(symbol)
        payload = await self.get(
            "https://api.kraken.com/0/public/Ticker", pair=self._native.get(symbol, symbol.replace("-", "/"))
        )
        if payload.get("error") or not payload.get("result"):
            raise AdapterError("Kraken public ticker unavailable")
        value = next(iter(payload["result"].values()))
        return Ticker(self.exchange, symbol, value["b"][0], value["a"][0], value["v"][1])

    async def stream_trades(self, symbol: str) -> AsyncIterator[TradeEvent]:
        validate_symbol(symbol)
        async with connect(
            "wss://ws.kraken.com/v2", open_timeout=15, max_size=4_000_000, max_queue=32
        ) as socket:
            await socket.send(
                json.dumps(
                    {
                        "method": "subscribe",
                        "params": {
                            "channel": "trade",
                            "symbol": [symbol.replace("-", "/")],
                            "snapshot": False,
                        },
                    }
                )
            )
            async for raw in socket:
                message = json.loads(raw, parse_float=Decimal)
                if message.get("success") is False:
                    raise AdapterError("Kraken public trade subscription rejected")
                if message.get("channel") == "trade":
                    for value in message["data"]:
                        if value["symbol"] != symbol.replace("-", "/"):
                            raise AdapterError("Kraken trade identity mismatch")
                        timestamp = int(
                            datetime.fromisoformat(value["timestamp"].replace("Z", "+00:00")).timestamp()
                            * 1000
                        )
                        yield TradeEvent(
                            self.exchange,
                            symbol,
                            str(value["trade_id"]),
                            decimal_text(value["price"]),
                            decimal_text(value["qty"]),
                            value["side"],
                            timestamp,
                        )
