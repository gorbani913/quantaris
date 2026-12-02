"""Provider-neutral public market data contracts; no account or order operations."""

from __future__ import annotations

import re
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Literal, Protocol
from decimal import Decimal, InvalidOperation


def now_ms() -> int:
    return time.time_ns() // 1_000_000


def decimal_text(value) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int, Decimal)):
        raise AdapterError("Exact market field requires bounded decimal input")
    if isinstance(value, str) and len(value) > 80:
        raise AdapterError("Invalid bounded market decimal")
    if type(value) is int and value.bit_length() > 256:
        raise AdapterError("Invalid bounded market decimal")
    try:
        parsed = value if isinstance(value, Decimal) else Decimal(value)
    except (InvalidOperation, ValueError) as error:
        raise AdapterError("Invalid bounded market decimal") from error
    if not parsed.is_finite() or parsed < 0:
        raise AdapterError("Invalid bounded market decimal")
    parts = parsed.as_tuple()
    # Bound expansion BEFORE fixed formatting. A tiny numeric JSON exponent
    # must never amplify into a gigabyte-sized output allocation.
    if abs(parts.exponent) > 36 or len(parts.digits) > 72 or parsed.adjusted() > 36:
        raise AdapterError("Invalid bounded market decimal exponent")
    text = format(parsed, "f")
    if len(text) > 80:
        raise AdapterError("Invalid bounded market decimal")
    return text


def optional_decimal(value) -> str | None:
    return None if value is None or value == "" else decimal_text(value)


@dataclass(frozen=True, slots=True)
class Market:
    exchange: str
    symbol: str
    base: str
    quote: str
    price_increment: str | None = None
    quantity_increment: str | None = None
    status: str = "online"
    min_quantity: str | None = None
    min_notional: str | None = None
    volume_24h_base: str | None = None
    volume_24h_quote: str | None = None
    native_base: str | None = None
    native_quote: str | None = None
    asset_identity_verified: bool = False
    native_status: str | None = None
    trading_restrictions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class FeeSchedule:
    maker_rate: str | None
    taker_rate: str | None
    source_url: str
    verified_at: str
    assumption: str
    account_specific: bool = False
    limitations: str = "Public schedule only; actual account/pair fees must be verified before trading"


@dataclass(frozen=True, slots=True)
class TradeEvent:
    exchange: str
    symbol: str
    trade_id: str
    price: str
    quantity: str
    side: str | None = None
    exchange_time_ms: int | None = None
    received_time_ms: int = field(default_factory=now_ms)

    def __post_init__(self) -> None:
        # Local import avoids the domain -> BookEvent module dependency cycle.
        # Trades cannot use a book's zero-quantity deletion convention.
        from quantaris.domain import exact

        try:
            exact(self.price, positive=True)
            exact(self.quantity, positive=True)
        except ValueError as error:
            raise AdapterError("Trade price and quantity require positive bounded exact decimals") from error
        if type(self.received_time_ms) is not int or not 0 < self.received_time_ms <= 2**63 - 1:
            raise AdapterError("Invalid trade receive timestamp")
        if self.exchange_time_ms is not None and (
            type(self.exchange_time_ms) is not int or not 0 <= self.exchange_time_ms <= 2**63 - 1
        ):
            raise AdapterError("Invalid trade exchange timestamp")


@dataclass(frozen=True, slots=True)
class Ticker:
    exchange: str
    symbol: str
    bid: str | None = None
    ask: str | None = None
    volume_24h_base: str | None = None
    volume_24h_quote: str | None = None
    received_time_ms: int = field(default_factory=now_ms)

    def __post_init__(self) -> None:
        from quantaris.domain import exact

        try:
            for value in (self.bid, self.ask):
                if value is not None:
                    exact(value, positive=True)
            for value in (self.volume_24h_base, self.volume_24h_quote):
                if value is not None:
                    exact(value)
        except ValueError as error:
            raise AdapterError(
                "Ticker fields require bounded exact decimals and positive available prices"
            ) from error
        if type(self.received_time_ms) is not int or not 0 < self.received_time_ms <= 2**63 - 1:
            raise AdapterError("Invalid ticker receive timestamp")


@dataclass(frozen=True, slots=True)
class BookEvent:
    exchange: str
    symbol: str
    bids: list[tuple[str, str]]
    asks: list[tuple[str, str]]
    kind: Literal["snapshot", "delta"]
    sequence: int | None = None
    previous_sequence: int | None = None
    exchange_time_ms: int | None = None
    received_time_ms: int = field(default_factory=now_ms)


class AdapterError(ValueError):
    """Public transport or protocol failure; requires a fresh connection/snapshot."""


class RestrictedExchange(AdapterError):
    """Deployment jurisdiction does not permit enabling this integration."""


class RateLimited(AdapterError):
    def __init__(self, retry_after: float = 60.0) -> None:
        self.retry_after = max(1.0, min(retry_after, 3600.0))
        super().__init__("Public endpoint rate limit; wait before reconnecting")


class PublicAdapter(Protocol):
    exchange: str
    capabilities: dict[str, bool]
    fee_schedule: FeeSchedule

    async def discover(self) -> list[Market]: ...

    def stream(self, symbol: str) -> AsyncIterator[BookEvent]: ...

    async def ticker(self, symbol: str) -> Ticker: ...

    def stream_trades(self, symbol: str) -> AsyncIterator[TradeEvent]: ...

    async def close(self) -> None: ...


def normalized_symbol(base: str, quote: str) -> str:
    if not all(isinstance(part, str) and re.fullmatch(r"[A-Z0-9]{1,25}", part) for part in (base, quote)):
        raise AdapterError("Invalid market asset identifier")
    return f"{base}-{quote}"


def validate_symbol(symbol: str) -> str:
    parts = symbol.split("-")
    if len(parts) != 2:
        raise AdapterError("Expected normalized BASE-QUOTE symbol")
    return normalized_symbol(*parts)


def levels(values: list) -> list[tuple[str, str]]:
    if not isinstance(values, list) or len(values) > 100_000:
        raise AdapterError("Invalid or excessive depth levels")
    result = []
    for entry in values:
        if not isinstance(entry, (list, tuple)) or len(entry) < 2:
            raise AdapterError("Malformed depth level")
        if not all(isinstance(value, str) and len(value) <= 80 for value in entry[:2]):
            raise AdapterError("Depth prices and quantities must be decimal strings")
        result.append((entry[0], entry[1]))
    return result
