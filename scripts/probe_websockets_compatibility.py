"""Opt-in bounded stateless official public depth/resubscription probe; no DB/service.

Optional manual verification; excluded from deterministic CI. Explicit --run-public required.
No discovery scan, credentials, order/account APIs, process or database operations.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import platform
import time
from contextlib import aclosing
from datetime import UTC, datetime
from pathlib import Path

import websockets

from quantaris.adapters import (
    BinanceUSAdapter,
    BitstampAdapter,
    CoinbaseAdapter,
    GeminiAdapter,
    KrakenAdapter,
)
from quantaris.adapters.base import AdapterError
from quantaris.domain import BookError, OrderBook

ADAPTERS = [CoinbaseAdapter, BinanceUSAdapter, KrakenAdapter, GeminiAdapter, BitstampAdapter]


def source_fingerprints():
    names = ["src/quantaris/domain.py", "src/quantaris/adapters/base.py"] + [
        f"src/quantaris/adapters/{cls.exchange}.py" for cls in ADAPTERS
    ]
    return {
        name: {"sha256": hashlib.sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
        for name in names
    }


async def session(adapter, budget_seconds):
    result = {"symbol": "BTC-USD", "events": 0, "snapshot": False, "delta": False, "book_valid": False}
    started = time.monotonic()
    book = OrderBook(adapter.exchange, "BTC-USD")
    async with asyncio.timeout(budget_seconds), aclosing(adapter.stream("BTC-USD")) as stream:
        async for event in stream:
            book.apply(event)
            result["events"] += 1
            result[event.kind] = True
            if event.kind == "snapshot":
                result["snapshot_levels"] = {"bids": len(event.bids), "asks": len(event.asks)}
            result["last_sequence"] = event.sequence
            if result["snapshot"] and result["delta"]:
                result.update(
                    book_valid=book.valid,
                    book_bid_levels=len(book.bids),
                    book_ask_levels=len(book.asks),
                    last_received_time_ms=event.received_time_ms,
                    last_exchange_time_ms=event.exchange_time_ms,
                )
                break
    result["elapsed_seconds"] = round(time.monotonic() - started, 4)
    result["passed"] = bool(result["snapshot"] and result["delta"] and result["book_valid"])
    return result


async def venue(cls, budget_seconds):
    adapter = cls()
    result = {"exchange": cls.exchange, "public_only": True, "sessions": [], "passed": False}
    try:
        # Fresh stream invocation must reacquire a complete authoritative snapshot;
        # no stale in-memory book is reused after the deliberate client close.
        for attempt in range(2):
            outcome = await session(adapter, budget_seconds)
            outcome["attempt"] = attempt + 1
            result["sessions"].append(outcome)
        result["passed"] = all(item["passed"] for item in result["sessions"])
        result["resubscription_verified"] = result["passed"]
    except Exception as error:
        result["error_type"] = type(error).__name__
        if isinstance(error, (AdapterError, BookError)):
            result["validation_error"] = str(error)[:160]
    finally:
        await adapter.close()
    print(json.dumps(result), flush=True)
    return result


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-public", action="store_true")
    parser.add_argument("--timeout", type=float, default=40)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.run_public:
        parser.error("Public probe requires explicit --run-public and current task authorization")
    if not 5 <= args.timeout <= 60:
        parser.error("Session timeout must be bounded between5and60seconds")
    before = source_fingerprints()
    report = {
        "verified_at_utc": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "websockets_version": websockets.__version__,
        "public_only": True,
        "trading_enabled": False,
        "method": "Known official BTC-USD spot book; two bounded fresh connections per venue; no discovery/DB/service",
        "limitations": "Client-initiated close/resubscription is not an observed spontaneous reconnect, a soak or an SLO. No claim of one-way/execution latency or private eligibility.",
        "source_fingerprints_before": before,
    }
    report["results"] = await asyncio.gather(*(venue(cls, args.timeout) for cls in ADAPTERS))
    after = source_fingerprints()
    report["source_fingerprints_after"] = after
    report["source_changed_during_run"] = before != after
    report["passed"] = not report["source_changed_during_run"] and all(
        item["passed"] for item in report["results"]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
