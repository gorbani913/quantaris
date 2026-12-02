"""Deterministic order books: exact decimals, atomic validation, fail-closed freshness."""

from decimal import Decimal, InvalidOperation
import heapq
import re
from typing import Any
from .adapters.base import BookEvent

_DECIMAL = re.compile(r"^[0-9]{1,24}(?:\.[0-9]{1,18})?$")


def exact(value: str, *, positive: bool = False) -> Decimal:
    if not isinstance(value, str) or not _DECIMAL.fullmatch(value):
        raise ValueError("price and quantity require bounded plain decimal strings")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc
    if positive and result <= 0:
        raise ValueError("price must be positive")
    return result


class BookError(ValueError):
    """Caller must invalidate and acquire a fresh snapshot."""


class OrderBook:
    def __init__(self, exchange: str, symbol: str, max_levels: int = 100000) -> None:
        self.exchange, self.symbol = exchange, symbol
        self.bids: dict[Decimal, Decimal] = {}
        self.asks: dict[Decimal, Decimal] = {}
        self.sequence: int | None = None
        self.received_time_ms = 0
        self.exchange_time_ms: int | None = None
        self.valid = False
        self.reason = "awaiting snapshot"
        self.max_levels = max_levels

    def invalidate(self, reason: str) -> None:
        self.valid = False
        self.reason = reason

    def apply(self, event: BookEvent) -> bool:
        try:
            return self._apply(event)
        except (ValueError, TypeError, AttributeError) as exc:
            self.invalidate(str(exc))
            raise BookError(str(exc)) from exc

    def _apply(self, event: BookEvent) -> bool:
        if event.exchange != self.exchange or event.symbol != self.symbol:
            raise BookError("event identity mismatch")
        if event.kind not in {"snapshot", "delta"}:
            raise BookError("unknown book event kind")
        if type(event.received_time_ms) is not int or event.received_time_ms <= 0:
            raise BookError("invalid receive timestamp")
        if event.received_time_ms > 2**63 - 1:
            raise BookError("receive timestamp exceeds int64 storage range")
        if event.exchange_time_ms is not None and (
            type(event.exchange_time_ms) is not int or not 0 <= event.exchange_time_ms <= 2**63 - 1
        ):
            raise BookError("invalid exchange timestamp")
        for sequence in (event.sequence, event.previous_sequence):
            if sequence is not None and (type(sequence) is not int or sequence < 0):
                raise BookError("invalid sequence")
        if event.kind == "delta":
            if not self.valid:
                raise BookError("delta before valid snapshot")
            if self.sequence is not None and event.sequence is None:
                raise BookError("sequenced stream lost sequence")
            if self.sequence is not None and event.sequence is not None:
                if event.sequence <= self.sequence:
                    return False  # replayed/duplicate message cannot refresh freshness
                if event.previous_sequence != self.sequence:
                    raise BookError("sequence gap")
            if event.received_time_ms < self.received_time_ms:
                raise BookError("out-of-order receive timestamp")
        bids = {} if event.kind == "snapshot" else self.bids.copy()
        asks = {} if event.kind == "snapshot" else self.asks.copy()
        for side, updates in ((bids, event.bids), (asks, event.asks)):
            if len(updates) > self.max_levels:
                raise BookError("oversized update")
            for price, quantity in updates:
                p, q = exact(price, positive=True), exact(quantity)
                if q == 0:
                    side.pop(p, None)
                else:
                    side[p] = q
            if len(side) > self.max_levels:
                raise BookError("book level limit exceeded")
        if not bids or not asks or max(bids) >= min(asks):
            raise BookError("empty or crossed book")
        self.bids, self.asks = bids, asks
        self.sequence = event.sequence
        self.received_time_ms = event.received_time_ms
        self.exchange_time_ms = event.exchange_time_ms
        self.valid, self.reason = True, ""
        return True

    def view(self, now_ms: int, stale_ms: int, depth: int = 20) -> dict[str, Any]:
        age_ms = now_ms - self.received_time_ms
        stale = not self.valid or age_ms < 0 or age_ms > stale_ms
        return {
            "exchange": self.exchange,
            "symbol": self.symbol,
            "bids": [[format(p, "f"), format(q, "f")] for p, q in heapq.nlargest(depth, self.bids.items())],
            "asks": [[format(p, "f"), format(q, "f")] for p, q in heapq.nsmallest(depth, self.asks.items())],
            "sequence": self.sequence,
            "received_time_ms": self.received_time_ms,
            "exchange_time_ms": self.exchange_time_ms,
            "stale": stale,
            "valid": self.valid,
            "reason": self.reason,
        }
