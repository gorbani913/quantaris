"""Provider-neutral public market data contracts; no account or order operations."""

from __future__ import annotations

import re
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Literal, Protocol


def now_ms() -> int:
    return time.time_ns() // 1_000_000


@dataclass(frozen=True, slots=True)
class Market:
    exchange: str
    symbol: str
    base: str
    quote: str
    price_increment: str | None = None
    quantity_increment: str | None = None
    status: str = "online"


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

    async def discover(self) -> list[Market]: ...

    def stream(self, symbol: str) -> AsyncIterator[BookEvent]: ...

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
