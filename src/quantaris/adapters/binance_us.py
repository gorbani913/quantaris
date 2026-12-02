"""Binance.US only: public spot discovery and snapshot/diff reconciliation."""

from __future__ import annotations

import asyncio
import json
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
    optional_decimal,
    levels,
    normalized_symbol,
    now_ms,
    validate_symbol,
)
from .http import PublicHTTP


def parse_exchange_info(payload: dict, exchange: str = "binance_us") -> list[Market]:
    result = []
    for item in payload["symbols"]:
        base, quote = item["baseAsset"], item["quoteAsset"]
        filters = {value["filterType"]: value for value in item.get("filters", [])}
        result.append(
            Market(
                exchange,
                normalized_symbol(base, quote),
                base,
                quote,
                optional_decimal(filters.get("PRICE_FILTER", {}).get("tickSize")),
                optional_decimal(filters.get("LOT_SIZE", {}).get("stepSize")),
                "online" if item["status"] == "TRADING" else "offline",
                optional_decimal(filters.get("LOT_SIZE", {}).get("minQty")),
                optional_decimal(filters.get("NOTIONAL", filters.get("MIN_NOTIONAL", {})).get("minNotional")),
                native_base=base,
                native_quote=quote,
                native_status=item["status"],
            )
        )
    return result


def parse_depth(message: dict, symbol: str, previous: int) -> BookEvent | None:
    if message.get("e") != "depthUpdate" or message.get("s") != symbol.replace("-", ""):
        raise AdapterError("Unexpected Binance.US stream event")
    first, last = message["U"], message["u"]
    if (
        not all(
            isinstance(value, int) and not isinstance(value, bool) and value >= 0 for value in (first, last)
        )
        or first > last
    ):
        raise AdapterError("Malformed Binance.US sequence range")
    if last <= previous:
        return None
    if first > previous + 1:
        raise AdapterError("Binance.US sequence gap; rebuild from snapshot")
    return BookEvent(
        "binance_us",
        symbol,
        levels(message["b"]),
        levels(message["a"]),
        "delta",
        last,
        previous,
        message.get("E"),
        now_ms(),
    )


class BinanceUSAdapter(PublicHTTP):
    exchange = "binance_us"
    capabilities = {
        "discovery": True,
        "order_book": True,
        "incremental_book": True,
        "checksum": False,
        "ticker": True,
        "trade_stream": True,
    }
    fee_schedule = FeeSchedule(
        "0",
        "0.0002",
        "https://www.binance.us/fees",
        "2026-12-01",
        "Published retail standard spot0%maker/0.02%taker,no BNB or institutional discounts",
        limitations="BNB/USD has0.01%taker; store conservative higher standard pair rate;actual account/pair confirmation still required",
    )

    async def discover(self) -> list[Market]:
        return parse_exchange_info(await self.get("https://api.binance.us/api/v3/exchangeInfo"))

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        validate_symbol(symbol)
        native = symbol.replace("-", "")
        start = time.perf_counter()
        # websockets buffers frames while the REST snapshot is fetched. Frame queue
        # and message size are bounded; backpressure is never silently discarded.
        async with connect(
            f"wss://stream.binance.us:9443/ws/{native.lower()}@depth@100ms",
            open_timeout=15,
            ping_interval=20,
            ping_timeout=20,
            max_size=4_000_000,
            max_queue=1024,
        ) as socket:
            self.ws_connect_latency_ms = (time.perf_counter() - start) * 1000
            first_message = json.loads(await asyncio.wait_for(socket.recv(), timeout=30))
            if first_message.get("e") != "depthUpdate":
                raise AdapterError("Binance.US depth subscription failed")
            snapshot = None
            for _ in range(3):
                snapshot = await self.get("https://api.binance.us/api/v3/depth", symbol=native, limit=5000)
                if snapshot["lastUpdateId"] >= first_message["U"] - 1:
                    break
            else:
                raise AdapterError("Binance.US snapshot is behind buffered stream")
            previous = snapshot["lastUpdateId"]
            yield BookEvent(
                self.exchange,
                symbol,
                levels(snapshot["bids"]),
                levels(snapshot["asks"]),
                "snapshot",
                previous,
                received_time_ms=now_ms(),
            )
            event = parse_depth(first_message, symbol, previous)
            if event is not None:
                previous = event.sequence
                yield event
            async for raw in socket:
                event = parse_depth(json.loads(raw), symbol, previous)
                if event is not None:
                    previous = event.sequence
                    yield event

    async def ticker(self, symbol: str) -> Ticker:
        validate_symbol(symbol)
        value = await self.get("https://api.binance.us/api/v3/ticker/24hr", symbol=symbol.replace("-", ""))
        return Ticker(
            self.exchange,
            symbol,
            optional_decimal(value.get("bidPrice")),
            optional_decimal(value.get("askPrice")),
            optional_decimal(value.get("volume")),
            optional_decimal(value.get("quoteVolume")),
        )

    async def stream_trades(self, symbol: str) -> AsyncIterator[TradeEvent]:
        validate_symbol(symbol)
        native = symbol.replace("-", "")
        async with connect(
            f"wss://stream.binance.us:9443/ws/{native.lower()}@trade",
            open_timeout=15,
            max_size=4_000_000,
            max_queue=32,
        ) as socket:
            async for raw in socket:
                item = json.loads(raw)
                if item.get("e") != "trade" or item.get("s") != native:
                    raise AdapterError("Binance.US public trade identity mismatch")
                price, quantity = levels([[item["p"], item["q"]]])[0]
                yield TradeEvent(
                    self.exchange,
                    symbol,
                    str(item["t"]),
                    price,
                    quantity,
                    "sell" if item["m"] else "buy",
                    item["T"],
                )
