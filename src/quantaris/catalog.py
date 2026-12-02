"""Dynamic discovery/overlap selection; monitoring policy, not opportunity detection."""

from __future__ import annotations

from dataclasses import asdict
from decimal import Decimal, InvalidOperation
from typing import Any

from .adapters.base import Market
from .assets import identify


def market_record(market: Market, active: set[tuple[str, str]]) -> dict[str, Any]:
    result = asdict(market)
    base = identify(market.exchange, getattr(market, "native_base", None) or market.base, market.base)
    quote = identify(market.exchange, getattr(market, "native_quote", None) or market.quote, market.quote)
    result.update(
        {
            "base_asset_id": base.identifier,
            "quote_asset_id": quote.identifier,
            "asset_identity_verified": base.verified and quote.verified,
            "identity_scope": base.scope,
            "identity_source_url": base.source_url,
            "transfer_compatibility": "unverified",
            "active": (market.exchange, market.symbol) in active,
        }
    )
    return result


def build_catalog(
    markets: list[Market],
    *,
    max_per_exchange: int = 3,
    preferred_quotes: tuple[str, ...] = ("USD", "USDT", "USDC"),
    min_quote_volume: str = "0",
    max_min_notional: str = "200",
    allow_unverified: bool = False,
    active: set[tuple[str, str]] | None = None,
    fees: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    active = active or set()
    records = [market_record(market, active) for market in markets]
    groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for record in records:
        if record["status"] == "online" and record["asset_identity_verified"]:
            groups.setdefault((record["base_asset_id"], record["quote_asset_id"]), []).append(record)
    overlaps = [
        {
            "base_asset_id": base,
            "quote_asset_id": quote,
            "symbol": items[0]["symbol"],
            "exchanges": sorted({item["exchange"] for item in items}),
            "count": len({item["exchange"] for item in items}),
        }
        for (base, quote), items in groups.items()
        if len({item["exchange"] for item in items}) >= 2
    ]
    counts = {(item["base_asset_id"], item["quote_asset_id"]): item["count"] for item in overlaps}

    def volume(item: dict[str, Any]) -> Decimal:
        try:
            result = Decimal(item.get("volume_24h_quote") or "0")
            return result if result.is_finite() and result >= 0 else Decimal(0)
        except InvalidOperation:
            return Decimal(0)

    references = {
        key: max((volume(item) for item in items), default=Decimal(0)) for key, items in groups.items()
    }
    for item in records:
        key = item["base_asset_id"], item["quote_asset_id"]
        reference = references.get(key, Decimal(0))
        item["monitoring_reference_quote_volume"] = format(reference, "f") if reference > 0 else None
        item["monitoring_reference_exchanges"] = sorted(
            {peer["exchange"] for peer in groups.get(key, []) if reference > 0 and volume(peer) == reference}
        )
        item["monitoring_reference_scope"] = (
            "Same canonical pair/quote public-volume proxy for monitor relevance; not this venue's volume, executable liquidity or a profit signal"
        )

    def priority(item: dict[str, Any]) -> tuple[Any, ...]:
        overlap_count = counts.get((item["base_asset_id"], item["quote_asset_id"]), 0)
        quote_rank = (
            preferred_quotes.index(item["quote"])
            if item["quote"] in preferred_quotes
            else len(preferred_quotes)
        )
        reference = references.get((item["base_asset_id"], item["quote_asset_id"]), Decimal(0))
        return (
            -overlap_count,
            quote_rank,
            reference.copy_negate(),
            volume(item).copy_negate(),
            item["symbol"],
        )

    selected: list[dict[str, str]] = []
    selections: dict[str, int] = {}
    for item in sorted(records, key=priority):
        reasons = []
        if item["status"] != "online":
            reasons.append("market offline")
        if item["quote"] not in preferred_quotes:
            reasons.append("quote outside configured monitoring set")
        if not item["asset_identity_verified"] and not allow_unverified:
            reasons.append("unverified asset identity")
        if min_quote_volume != "0" and (
            item.get("volume_24h_quote") is None or volume(item) < Decimal(min_quote_volume)
        ):
            reasons.append("unknown or insufficient public quote volume")
        notional = item.get("min_notional")
        if notional is not None:
            try:
                amount = Decimal(notional)
                if not amount.is_finite() or amount < 0 or amount > Decimal(max_min_notional):
                    reasons.append("minimum order exceeds configured quote-unit budget")
            except InvalidOperation:
                reasons.append("invalid minimum order metadata")
        if selections.get(item["exchange"], 0) >= max_per_exchange:
            reasons.append("configured subscription budget")
        if not reasons:
            selected.append({"exchange": item["exchange"], "symbol": item["symbol"]})
            selections[item["exchange"]] = selections.get(item["exchange"], 0) + 1
        item["selection_reason"] = (
            "; ".join(reasons)
            if reasons
            else "overlap, explicit quote, public volume and bounded venue budget"
        )
        item["overlap_count"] = counts.get((item["base_asset_id"], item["quote_asset_id"]), 0)
    return {
        "markets": records,
        "overlaps": sorted(overlaps, key=lambda item: (-item["count"], item["symbol"])),
        "selection": {
            "max_markets_per_exchange": max_per_exchange,
            "preferred_quotes": list(preferred_quotes),
            "min_quote_volume": min_quote_volume,
            "max_min_notional": max_min_notional,
            "active": [{"exchange": exchange, "symbol": symbol} for exchange, symbol in sorted(active)],
            "planned": selected,
            "criteria": "verified identity; online; overlap; quote preference; canonical same-quote public-volume reference proxy; reported venue volume; minimum notional; bounded count",
            "limitations": "Unknown fees, volumes or trading constraints are not zero. Liquidity and spread are measured from active books; no executable opportunity is asserted.",
        },
        "fees": fees or [],
        "counts": {"discovered": len(records), "active": len(active), "overlapping_pairs": len(overlaps)},
    }
