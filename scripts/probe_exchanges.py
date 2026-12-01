"""Explicit public-only connectivity evidence, separated from deterministic CI."""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from quantaris.adapters import BinanceUSAdapter, BitrueAdapter, CoinbaseAdapter, RestrictedExchange
from quantaris.domain import OrderBook
from quantaris.domain import BookError


async def probe(adapter, duration: float) -> dict:
    result = {"exchange": adapter.exchange, "trading_enabled": False, "public_only": True,
              "markets": 0, "events": 0, "snapshot_received": False, "delta_received": False}
    try:
        async with asyncio.timeout(duration):
            markets = await adapter.discover()
            result["markets"] = len(markets)
            target = next((market for market in markets if market.base == "BTC" and market.quote in ("USD", "USDT")
                           and market.status == "online"), None)
            if target is None:
                result["status"] = "no_eligible_btc_market"
                return result
            result["market"] = asdict(target)
            book = OrderBook(adapter.exchange, target.symbol)
            apply_samples = []
            async for event in adapter.stream(target.symbol):
                result["received_event_bid_levels"] = len(event.bids)
                result["received_event_ask_levels"] = len(event.asks)
                if event.kind == "snapshot":
                    result["snapshot_levels"] = {"bids": len(event.bids), "asks": len(event.asks)}
                start = time.perf_counter()
                book.apply(event)
                elapsed = (time.perf_counter() - start) * 1000
                apply_samples.append(elapsed)
                result["domain_apply_ms"] = {"samples": len(apply_samples), "min": min(apply_samples),
                                              "max": max(apply_samples), "latest": elapsed}
                result["events"] += 1
                result[f"{event.kind}_received"] = True
                result["last_sequence"] = event.sequence
                result["last_receive_time_ms"] = event.received_time_ms
                result["last_bid_levels"] = len(event.bids)
                result["last_ask_levels"] = len(event.asks)
                result["book_valid"] = book.valid
                result["book_bid_levels"] = len(book.bids)
                result["book_ask_levels"] = len(book.asks)
                if result["snapshot_received"] and result["delta_received"] and result["events"] >= 3:
                    result["status"] = "public_snapshot_and_deltas_verified"
                    break
    except RestrictedExchange as error:
        result["status"] = "restricted_not_attempted"
        result["error"] = str(error)
    except TimeoutError:
        result["status"] = "timeout"
    except Exception as error:
        result["status"] = "failed"
        # Exception type is sufficient evidence without reflecting response bodies,
        # headers, proxy URLs or private machine information into the repository.
        result["error_type"] = type(error).__name__
        if isinstance(error, BookError):
            result["validation_error"] = str(error)
        response = getattr(error, "response", None)
        if response is not None:
            result["http_status"] = getattr(response, "status_code", None)
    finally:
        result["rest_round_trip_ms"] = getattr(adapter, "rest_latency_ms", None)
        result["ws_connection_ms"] = getattr(adapter, "ws_connect_latency_ms", None)
        await adapter.close()
    return result


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=25)
    parser.add_argument("--output", type=Path, default=Path("docs/exchanges/CONNECTIVITY_RESULTS.json"))
    args = parser.parse_args()
    evidence = {"verified_at_utc": datetime.now(UTC).isoformat(),
                "method": "Bounded public spot discovery, snapshot and depth updates; no credentials or orders",
                "limitations": "Transport latency is not order execution latency. One bounded probe is not a soak test.",
                "results": []}
    for adapter in (CoinbaseAdapter(), BinanceUSAdapter(), BitrueAdapter()):
        result = await probe(adapter, args.timeout)
        evidence["results"].append(result)
        print(json.dumps(result), flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
