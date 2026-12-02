"""Bitstamp public spot US entity metadata and periodic snapshot/diff stream.

The venue's microtimestamp is an ordering clock, not a contiguous sequence or
checksum. Periodic authoritative snapshots prevent indefinite delta drift; no
undocumented gap-detection guarantee is claimed.
"""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator
from decimal import Decimal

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


def parse_book(message: dict, symbol: str, previous_timestamp: int | None) -> BookEvent | None:
    event_type = message.get("event")
    if event_type in {"bts:error", "bts:request_reconnect"}:
        raise AdapterError("Bitstamp subscription error or reconnect requested")
    if event_type != "data":
        return None
    channel = message.get("channel")
    native = symbol.replace("-", "").lower()
    if channel not in {f"order_book_{native}", f"diff_order_book_{native}"}:
        raise AdapterError("Bitstamp book channel mismatch")
    value = message["data"]
    try:
        timestamp = int(value["microtimestamp"])
    except (ValueError, TypeError, KeyError) as error:
        raise AdapterError("Bitstamp microtimestamp missing") from error
    if timestamp <= 0:
        raise AdapterError("Bitstamp invalid microtimestamp")
    snapshot = channel == f"order_book_{native}"
    if previous_timestamp is not None and timestamp <= previous_timestamp:
        return None
    if previous_timestamp is None and not snapshot:
        return None  # Initial authoritative WebSocket snapshot must anchor book.
    return BookEvent(
        "bitstamp",
        symbol,
        levels(value["bids"]),
        levels(value["asks"]),
        "snapshot" if snapshot else "delta",
        exchange_time_ms=timestamp // 1000,
        received_time_ms=now_ms(),
    )


class BitstampAdapter(PublicHTTP):
    exchange = "bitstamp"
    capabilities = {
        "discovery": True,
        "order_book": True,
        "incremental_book": True,
        "checksum": False,
        "ticker": True,
        "trade_stream": True,
    }
    fee_schedule = FeeSchedule(
        None,
        None,
        "https://www.bitstamp.net/fee-schedule/",
        "2026-12-01",
        "Retail low-volume API spot; official fee page currently returns bot challenge",
        limitations="Unknown is not zero; fee rates require readable current primary evidence",
    )

    def __init__(self, client=None):
        super().__init__(client)
        self._native: dict[str, str] = {}

    async def discover(self) -> list[Market]:
        values = await self.get_list("https://www.bitstamp.net/api/v2/markets/", entity="US_INC")
        tickers = await self.get_list("https://www.bitstamp.net/api/v2/ticker/")
        stats = {item["pair"]: item for item in tickers if "pair" in item}
        result = []
        for item in values:
            if item.get("market_type") != "SPOT":
                continue
            base, quote = item["base_currency"], item["counter_currency"]
            try:
                symbol = normalized_symbol(base, quote)
            except AdapterError:
                continue
            native = item["market_symbol"]
            self._native[symbol] = native
            ticker = stats.get(item["name"], {})
            result.append(
                Market(
                    self.exchange,
                    symbol,
                    base,
                    quote,
                    optional_decimal(item.get("tick_size"))
                    or format(Decimal(10) ** -item["counter_decimals"], "f"),
                    format(Decimal(10) ** -item["base_decimals"], "f"),
                    "online"
                    if item.get("trading") == "Enabled" and item.get("matching", "Enabled") == "Enabled"
                    else "offline",
                    optional_decimal(item.get("minimum_order_amount")),
                    optional_decimal(item.get("minimum_order_value")),
                    optional_decimal(ticker.get("volume")),
                    None,
                    base,
                    quote,
                    native_status=item.get("trading"),
                    trading_restrictions=()
                    if item.get("matching", "Enabled") == "Enabled"
                    else ("matching_disabled",),
                )
            )
        return result

    def native(self, symbol: str) -> str:
        validate_symbol(symbol)
        return self._native.get(symbol, symbol.replace("-", "").lower())

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        native = self.native(symbol)
        start = time.perf_counter()
        async with connect(
            "wss://ws.bitstamp.net",
            open_timeout=15,
            ping_interval=20,
            ping_timeout=20,
            max_size=8_000_000,
            max_queue=32,
        ) as socket:
            self.ws_connect_latency_ms = (time.perf_counter() - start) * 1000
            # Same connection provides periodic authoritative book anchors and
            # deltas. No unprovable REST-to-WebSocket sequence bridge is invented.
            for prefix in ("order_book_", "diff_order_book_"):
                await socket.send(
                    json.dumps({"event": "bts:subscribe", "data": {"channel": prefix + native}})
                )
            previous_timestamp = None
            async for raw in socket:
                message = json.loads(raw)
                event = parse_book(message, symbol, previous_timestamp)
                if event is not None:
                    previous_timestamp = int(message["data"]["microtimestamp"])
                    yield event

    async def ticker(self, symbol: str) -> Ticker:
        value = await self.get(f"https://www.bitstamp.net/api/v2/ticker/{self.native(symbol)}/")
        return Ticker(
            self.exchange,
            symbol,
            optional_decimal(value.get("bid")),
            optional_decimal(value.get("ask")),
            optional_decimal(value.get("volume")),
        )

    async def stream_trades(self, symbol: str) -> AsyncIterator[TradeEvent]:
        native = self.native(symbol)
        async with connect(
            "wss://ws.bitstamp.net", open_timeout=15, max_size=4_000_000, max_queue=32
        ) as socket:
            await socket.send(
                json.dumps({"event": "bts:subscribe", "data": {"channel": "live_trades_" + native}})
            )
            async for raw in socket:
                value = json.loads(raw)
                if value.get("event") in {"bts:error", "bts:request_reconnect"}:
                    raise AdapterError("Bitstamp trade subscription error or reconnect requested")
                if value.get("event") == "trade" and value.get("channel") == "live_trades_" + native:
                    item = value["data"]
                    price = item.get("price_str")
                    quantity = item.get("amount_str")
                    if price is None or quantity is None:
                        raise AdapterError("Bitstamp trade exact string fields missing")
                    levels([[price, quantity]])
                    yield TradeEvent(
                        self.exchange,
                        symbol,
                        str(item["id"]),
                        price,
                        quantity,
                        "buy" if item["type"] == 0 else "sell",
                        int(item["microtimestamp"]) // 1000,
                    )
