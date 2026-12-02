"""Bitrue is restricted for this United States deployment.

Offline protocol parsing is available for deterministic compatibility research.
No public or private Bitrue network connection is made by this adapter.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from .base import BookEvent, FeeSchedule, Market, RestrictedExchange, levels, now_ms

RESTRICTION = "Bitrue Terms of Use section 6 excludes United States users; integration disabled"


def parse_depth_fixture(message: dict, symbol: str) -> BookEvent:
    """Documented simple depth is a snapshot, with no documented gap/checksum contract."""
    tick = message["tick"]
    return BookEvent(
        "bitrue",
        symbol,
        levels(tick["buys"]),
        levels(tick["asks"]),
        "snapshot",
        exchange_time_ms=message.get("ts"),
        received_time_ms=now_ms(),
    )


class BitrueAdapter:
    exchange = "bitrue"
    capabilities = {
        "discovery": False,
        "order_book": False,
        "incremental_book": False,
        "checksum": False,
        "ticker": False,
        "trade_stream": False,
    }
    fee_schedule = FeeSchedule(
        None,
        None,
        "https://support.bitrue.com/hc/en-001/articles/4405473110681-Bitrue-Terms-of-Use",
        "2026-12-01",
        "Restricted US deployment; no account/promotion assumptions",
    )

    async def discover(self) -> list[Market]:
        raise RestrictedExchange(RESTRICTION)

    async def stream(self, symbol: str) -> AsyncIterator[BookEvent]:
        raise RestrictedExchange(RESTRICTION)
        yield  # pragma: no cover - preserves AsyncIterator contract, never reached

    async def close(self) -> None:
        return None
