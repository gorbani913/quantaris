"""Explicit public-only connectivity evidence, separated from deterministic CI."""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from dataclasses import asdict
from contextlib import aclosing
from datetime import UTC, datetime
from pathlib import Path

from quantaris.adapters import BinanceUSAdapter, BitrueAdapter, CoinbaseAdapter, RestrictedExchange
from quantaris.domain import OrderBook
from quantaris.domain import BookError
from quantaris.adapters.registry import PUBLIC_ADAPTERS, RESTRICTED_ADAPTERS
from quantaris.adapters.base import Market
from quantaris.catalog import build_catalog


async def probe(adapter, duration: float) -> dict:
    result = {
        "exchange": adapter.exchange,
        "trading_enabled": False,
        "public_only": True,
        "markets": 0,
        "events": 0,
        "snapshot_received": False,
        "delta_received": False,
    }
    try:
        async with asyncio.timeout(duration):
            markets = await adapter.discover()
            result["markets"] = len(markets)
            target = next(
                (
                    market
                    for market in markets
                    if market.base == "BTC" and market.quote in ("USD", "USDT") and market.status == "online"
                ),
                None,
            )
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
                result["domain_apply_ms"] = {
                    "samples": len(apply_samples),
                    "min": min(apply_samples),
                    "max": max(apply_samples),
                    "latest": elapsed,
                }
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


async def probe_market(adapter, market, duration: float) -> dict:
    result = {
        "symbol": market.symbol,
        "events": 0,
        "snapshots": 0,
        "deltas": 0,
        "book_valid": False,
        "ticker_verified": False,
        "trade_stream_verified": False,
    }
    samples = []
    try:
        book = OrderBook(adapter.exchange, market.symbol)
        async with asyncio.timeout(duration), aclosing(adapter.stream(market.symbol)) as stream:
            async for event in stream:
                started = time.perf_counter()
                book.apply(event)
                samples.append((time.perf_counter() - started) * 1000)
                result["events"] += 1
                result["snapshots" if event.kind == "snapshot" else "deltas"] += 1
                if result["events"] >= 5 and result["snapshots"] and result["deltas"]:
                    break
        result.update(
            {
                "book_valid": book.valid,
                "bid_levels": len(book.bids),
                "ask_levels": len(book.asks),
                "domain_apply_ms": {"samples": len(samples), "min": min(samples), "max": max(samples)},
            }
        )
        ticker = await asyncio.wait_for(adapter.ticker(market.symbol), timeout=20)
        result["ticker_verified"] = True
        result["ticker"] = asdict(ticker)
        async with asyncio.timeout(duration), aclosing(adapter.stream_trades(market.symbol)) as stream:
            trade = await anext(stream)
            result["trade_stream_verified"] = True
            result["trade_sample"] = asdict(trade)
        result["status"] = "verified"
    except TimeoutError:
        result["status"] = "timeout"
    except Exception as error:
        result["status"] = "failed"
        result["error_type"] = type(error).__name__
        if isinstance(error, (BookError, ValueError)) and type(error).__name__ in {
            "BookError",
            "AdapterError",
        }:
            result["validation_error"] = str(error)
    return result


async def expanded_probe(
    adapter,
    duration: float,
    discovery_timeout: float,
    count: int,
    discovered: dict[str, list[Market]] | None = None,
) -> dict:
    result = {
        "exchange": adapter.exchange,
        "public_only": True,
        "trading_enabled": False,
        "capabilities": adapter.capabilities,
        "fee_schedule": asdict(adapter.fee_schedule),
    }
    try:
        async with asyncio.timeout(discovery_timeout):
            markets = await adapter.discover()
        if discovered is not None:
            discovered[adapter.exchange] = markets
        result["markets_count"] = len(markets)
        result["online_markets_count"] = sum(market.status == "online" for market in markets)
        result["catalog_symbols"] = sorted({market.symbol for market in markets if market.status == "online"})
        candidates = [market for market in markets if market.status == "online"]
        # Verification deliberately samples liquid well-known pairs, separately
        # from the application's dynamic catalog and market selection policy.
        preferred = [
            market
            for symbol in ("BTC-USD", "ETH-USD", "BTC-USDT", "ETH-USDT")
            for market in candidates
            if market.symbol == symbol
        ]
        selected = (preferred + [market for market in candidates if market not in preferred])[:count]
        result["selected_metadata"] = [asdict(market) for market in selected]
        result["monitored_markets_count"] = len(selected)
        result["market_results"] = await asyncio.gather(
            *(probe_market(adapter, market, duration) for market in selected)
        )
        result["status"] = (
            "verified"
            if selected and all(item["status"] == "verified" for item in result["market_results"])
            else "incomplete"
        )
    except RestrictedExchange as error:
        result.update({"status": "restricted_not_attempted", "reason": str(error)})
    except TimeoutError:
        result["status"] = "discovery_timeout"
    except Exception as error:
        result.update({"status": "failed", "error_type": type(error).__name__})
    finally:
        result["rest_round_trip_ms"] = getattr(adapter, "rest_latency_ms", None)
        result["ws_connection_ms"] = getattr(adapter, "ws_connect_latency_ms", None)
        await adapter.close()
    print(
        json.dumps(
            {
                key: value
                for key, value in result.items()
                if key not in {"catalog_symbols", "selected_metadata"}
            }
        ),
        flush=True,
    )
    return result


def verified_overlap_counts(markets: list[Market]) -> dict[str, int]:
    """Count reviewed economic pairs, using the application's quarantine policy."""
    result = {market.exchange: 0 for market in markets}
    for overlap in build_catalog(markets)["overlaps"]:
        for exchange in overlap["exchanges"]:
            result[exchange] += 1
    return result


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=25)
    parser.add_argument(
        "--expanded",
        action="store_true",
        help="Verify all five public adapters, two markets, tickers and trades",
    )
    parser.add_argument("--discovery-timeout", type=float, default=300)
    parser.add_argument("--markets-per-exchange", type=int, default=2, choices=range(1, 5))
    parser.add_argument("--exchanges", default="", help="Comma-separated registry names, empty means all")
    parser.add_argument("--output", type=Path, default=Path("docs/exchanges/CONNECTIVITY_RESULTS.json"))
    args = parser.parse_args()
    evidence = {
        "verified_at_utc": datetime.now(UTC).isoformat(),
        "method": "Bounded public spot discovery, snapshot and depth updates; no credentials or orders",
        "limitations": "Transport latency is not order execution latency. One bounded probe is not a soak test.",
        "results": [],
    }
    if args.expanded:
        registry = {**PUBLIC_ADAPTERS, **RESTRICTED_ADAPTERS}
        names = args.exchanges.split(",") if args.exchanges else list(registry)
        if any(name not in registry for name in names):
            parser.error("Unknown public adapter name")
        discovered: dict[str, list[Market]] = {}
        evidence["results"] = await asyncio.gather(
            *(
                expanded_probe(
                    registry[name](),
                    args.timeout,
                    args.discovery_timeout,
                    args.markets_per_exchange,
                    discovered,
                )
                for name in names
            )
        )
        sets = {item["exchange"]: set(item.get("catalog_symbols", [])) for item in evidence["results"]}
        verified_counts = verified_overlap_counts(
            [market for markets in discovered.values() for market in markets]
        )
        for item in evidence["results"]:
            others = set().union(
                *(symbols for exchange, symbols in sets.items() if exchange != item["exchange"])
            )
            item["raw_symbol_overlap_count"] = len(sets[item["exchange"]] & others)
            item["overlapping_markets_count"] = verified_counts.get(item["exchange"], 0)
        evidence["overlap_method"] = (
            "overlapping_markets_count uses reviewed canonical base AND quote identities; "
            "unknown assets are quarantined. raw_symbol_overlap_count is unverified ticker text only."
        )
    else:
        for adapter in (CoinbaseAdapter(), BinanceUSAdapter(), BitrueAdapter()):
            result = await probe(adapter, args.timeout)
            evidence["results"].append(result)
            print(json.dumps(result), flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
