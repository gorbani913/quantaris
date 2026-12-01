"""Coinbase Advanced Trade public spot discovery and level2 stream."""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator
from datetime import datetime

from websockets.asyncio.client import connect

from .base import AdapterError, BookEvent, Market, levels, normalized_symbol, now_ms, validate_symbol
from .http import PublicHTTP


def connection_sequence(message: dict, previous: int | None) -> int | None:
    """Validate the shared connection sequence, including control envelopes.

    Subscription acknowledgements and heartbeat envelopes consume sequence
    numbers too. Market-only continuity would falsely flag their slots as gaps.
    """
    if message.get("type") == "error":
        raise AdapterError("Coinbase rejected public subscription")
    sequence = message.get("sequence_num")
    if type(sequence) is not int or sequence < 0:
        raise AdapterError("Coinbase connection sequence missing")
    if previous is not None:
        if sequence <= previous:
            return None
        if sequence != previous + 1:
            raise AdapterError("Coinbase connection sequence gap")
    return sequence


def parse_level2(message: dict, symbol: str, previous: int | None = None) -> BookEvent | None:
    if message.get("type") == "error":
        raise AdapterError("Coinbase rejected public subscription")
    if message.get("channel") != "l2_data":
        return None
    sequence = message.get("sequence_num")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
        raise AdapterError("Coinbase level2 sequence missing")
    if previous is not None:
        if sequence <= previous:
            return None
        # Connection continuity is checked before channel filtering in stream().
        # previous here refers only to the prior accepted market-data event.
    events = [event for event in message.get("events", []) if event.get("product_id") == symbol]
    if not events:
        raise AdapterError("Coinbase level2 product mismatch")
    kinds = {event.get("type") for event in events}
    if kinds not in ({"snapshot"}, {"update"}):
        raise AdapterError("Unexpected Coinbase level2 event type")
    bids, asks = [], []
    for event in events:
        for update in event.get("updates", []):
            side = update.get("side")
            if side not in ("bid", "offer"):
                raise AdapterError("Unexpected Coinbase depth side")
            target = bids if side == "bid" else asks
            target.extend(levels([[update["price_level"], update["new_quantity"]]]))
    exchange_time = None
    if message.get("timestamp"):
        exchange_time = int(datetime.fromisoformat(message["timestamp"].replace("Z", "+00:00")).timestamp() * 1000)
    return BookEvent("coinbase", symbol, bids, asks, "snapshot" if "snapshot" in kinds else "delta",
                     sequence, previous, exchange_time, now_ms())


class CoinbaseAdapter(PublicHTTP):
    exchange = "coinbase"

    async def discover(self) -> list[Market]:
        result: list[Market] = []
        # Public discovery is offset paginated; restrict to spot products.
        for offset in range(0, 100_000, 1000):
            payload = await self.get("https://api.coinbase.com/api/v3/brokerage/market/products",
                                     product_type="SPOT", limit=1000, offset=offset)
            products = payload.get("products", [])
            for item in products:
                if item.get("product_type", "SPOT") != "SPOT":
                    continue
                base, quote = item["base_currency_id"], item["quote_currency_id"]
                symbol = normalized_symbol(base, quote)
                if symbol != item["product_id"]:
                    continue
                result.append(Market(self.exchange, symbol, base, quote,
                                     item.get("price_increment", item.get("quote_increment")),
                                     item.get("base_increment"),
                                     "offline" if item.get("is_disabled") or item.get("trading_disabled") else item.get("status", "online")))
            if len(products) < 1000:
                return result
        raise AdapterError("Coinbase product pagination limit exceeded")

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        validate_symbol(symbol)
        start = time.perf_counter()
        async with connect("wss://advanced-trade-ws.coinbase.com", open_timeout=15,
                           ping_interval=20, ping_timeout=20, max_size=16_000_000, max_queue=32) as socket:
            self.ws_connect_latency_ms = (time.perf_counter() - start) * 1000
            await socket.send(json.dumps({"type": "subscribe", "product_ids": [symbol], "channel": "level2"}))
            await socket.send(json.dumps({"type": "subscribe", "product_ids": [symbol], "channel": "heartbeats"}))
            previous = None
            previous_envelope = None
            async for raw in socket:
                message = json.loads(raw)
                sequence = connection_sequence(message, previous_envelope)
                if sequence is None:
                    continue
                previous_envelope = sequence
                event = parse_level2(message, symbol, previous)
                if event is not None:
                    if previous is None and event.kind != "snapshot":
                        raise AdapterError("Coinbase delta before snapshot")
                    previous = event.sequence
                    yield event
