"""Binance.US only: public spot discovery and snapshot/diff reconciliation."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator

from websockets.asyncio.client import connect

from .base import AdapterError, BookEvent, Market, levels, normalized_symbol, now_ms, validate_symbol
from .http import PublicHTTP


def parse_exchange_info(payload: dict, exchange: str = "binance_us") -> list[Market]:
    result = []
    for item in payload["symbols"]:
        base, quote = item["baseAsset"], item["quoteAsset"]
        filters = {value["filterType"]: value for value in item.get("filters", [])}
        result.append(Market(exchange, normalized_symbol(base, quote), base, quote,
                             filters.get("PRICE_FILTER", {}).get("tickSize"),
                             filters.get("LOT_SIZE", {}).get("stepSize"),
                             "online" if item["status"] == "TRADING" else "offline"))
    return result


def parse_depth(message: dict, symbol: str, previous: int) -> BookEvent | None:
    if message.get("e") != "depthUpdate" or message.get("s") != symbol.replace("-", ""):
        raise AdapterError("Unexpected Binance.US stream event")
    first, last = message["U"], message["u"]
    if not all(isinstance(value, int) and not isinstance(value, bool) and value >= 0 for value in (first, last)) or first > last:
        raise AdapterError("Malformed Binance.US sequence range")
    if last <= previous:
        return None
    if first > previous + 1:
        raise AdapterError("Binance.US sequence gap; rebuild from snapshot")
    return BookEvent("binance_us", symbol, levels(message["b"]), levels(message["a"]), "delta",
                     last, previous, message.get("E"), now_ms())


class BinanceUSAdapter(PublicHTTP):
    exchange = "binance_us"

    async def discover(self) -> list[Market]:
        return parse_exchange_info(await self.get("https://api.binance.us/api/v3/exchangeInfo"))

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        validate_symbol(symbol)
        native = symbol.replace("-", "")
        start = time.perf_counter()
        # websockets buffers frames while the REST snapshot is fetched. Frame queue
        # and message size are bounded; backpressure is never silently discarded.
        async with connect(f"wss://stream.binance.us:9443/ws/{native.lower()}@depth@100ms",
                           open_timeout=15, ping_interval=20, ping_timeout=20,
                           max_size=4_000_000, max_queue=1024) as socket:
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
            yield BookEvent(self.exchange, symbol, levels(snapshot["bids"]), levels(snapshot["asks"]),
                            "snapshot", previous, received_time_ms=now_ms())
            event = parse_depth(first_message, symbol, previous)
            if event is not None:
                previous = event.sequence
                yield event
            async for raw in socket:
                event = parse_depth(json.loads(raw), symbol, previous)
                if event is not None:
                    previous = event.sequence
                    yield event
