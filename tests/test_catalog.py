from decimal import Decimal

from quantaris.adapters.base import Market
from quantaris.assets import identify
from quantaris.catalog import build_catalog
from quantaris.runtime import depth_metrics


def market(exchange, base="BTC", quote="USD", **kwargs):
    return Market(exchange, f"{base}-{quote}", base, quote, **kwargs)


def test_explicit_identities_do_not_join_unknown_wrapped_or_quote_assets():
    assert identify("kraken", "XXBT", "BTC").identifier == identify("coinbase", "BTC").identifier
    assert identify("kraken", "ABC").identifier != identify("coinbase", "ABC").identifier
    assert not identify("coinbase", "WBTC").verified
    assert identify("coinbase", "WBTC").identifier != identify("coinbase", "BTC").identifier
    assert len({identify("coinbase", symbol).identifier for symbol in ("USD", "USDT", "USDC")}) == 3
    assert not identify("coinbase", "SOMETHING", "BTC").verified
    assert not identify("kraken", "XBT", "ETH").verified
    assert not identify("kraken", "XETH", "BTC").verified


def test_dynamic_overlap_selection_is_not_hardcoded_to_bitcoin():
    markets = [
        market(venue, base)
        for venue in ("coinbase", "kraken", "binance_us")
        for base in ("ADA", "DOGE", "LTC")
    ]
    catalog = build_catalog(markets, max_per_exchange=2)
    assert catalog["counts"]["discovered"] == 9
    assert len(catalog["selection"]["planned"]) == 6
    assert all(item["count"] == 3 for item in catalog["overlaps"])
    assert {item["symbol"] for item in catalog["selection"]["planned"]} == {"ADA-USD", "DOGE-USD"}
    extended = build_catalog(markets + [market("bitstamp", "ADA")], max_per_exchange=1)
    assert extended["overlaps"][0]["count"] == 4
    assert all(item["symbol"] == "ADA-USD" for item in extended["selection"]["planned"])


def test_quotes_unknown_assets_restrictions_and_minimums_remain_separate():
    markets = [
        market("coinbase"),
        market("kraken"),
        market("binance_us", quote="USDT"),
        market("coinbase", "UNKNOWN"),
        market("kraken", "UNKNOWN"),
        market("gemini", "LTC", status="offline"),
        market("bitstamp", "ADA", min_notional="500"),
    ]
    catalog = build_catalog(markets)
    assert [item["symbol"] for item in catalog["overlaps"]] == ["BTC-USD"]
    selected = catalog["selection"]["planned"]
    assert {item["symbol"] for item in selected} <= {"BTC-USD", "BTC-USDT"}
    unknown = next(item for item in catalog["markets"] if item["base"] == "UNKNOWN")
    assert "unverified" in unknown["selection_reason"]
    assert catalog["fees"] == []  # unknown is never represented as fee-free


def test_public_volume_filter_and_metadata_precision():
    markets = [
        market("coinbase", "ADA", volume_24h_quote="1000000000000000000.00000001"),
        market("coinbase", "DOGE", volume_24h_quote="10"),
        market("kraken", "ADA"),
    ]
    catalog = build_catalog(markets, min_quote_volume="100")
    assert catalog["selection"]["planned"] == [{"exchange": "coinbase", "symbol": "ADA-USD"}]
    assert catalog["markets"][0]["volume_24h_quote"].endswith(".00000001")


def test_exact_depth_metrics_are_plain_strings_and_invalid_books_have_no_metrics():
    metrics = depth_metrics(
        {
            "valid": True,
            "bids": [["9007199254740993.01", "0.00000001"]],
            "asks": [["9007199254740993.02", "0.00000002"]],
        }
    )
    assert metrics["spread"] == "0.01"
    assert Decimal(metrics["bid_depth_notional"]) == Decimal("90071992.5474099301")
    assert "E" not in metrics["spread_bps"]
    assert depth_metrics({"valid": False, "bids": [], "asks": []}) == {}


def test_monitoring_uses_same_quote_peer_reference_without_fabricating_local_volume():
    markets = [
        market("coinbase", "ADA", volume_24h_quote="10"),
        market("coinbase", "SOL", volume_24h_quote="100000"),
        market("binance_us", "ADA"),
        market("binance_us", "SOL"),
    ]
    catalog = build_catalog(markets, max_per_exchange=1)
    assert {item["symbol"] for item in catalog["selection"]["planned"]} == {"SOL-USD"}
    unknown_local = next(
        item for item in catalog["markets"] if item["exchange"] == "binance_us" and item["base"] == "SOL"
    )
    assert unknown_local["volume_24h_quote"] is None
    assert unknown_local["monitoring_reference_quote_volume"] == "100000"
    assert unknown_local["monitoring_reference_exchanges"] == ["coinbase"]
    assert "not this venue" in unknown_local["monitoring_reference_scope"]
    separate_quote = build_catalog(
        markets + [market("kraken", "ADA", quote="USDT", volume_24h_quote="999999999")], max_per_exchange=1
    )
    usd_ada = next(
        item for item in separate_quote["markets"] if item["exchange"] == "coinbase" and item["base"] == "ADA"
    )
    assert usd_ada["monitoring_reference_quote_volume"] == "10"
