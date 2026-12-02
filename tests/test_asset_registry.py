"""Reviewed per-venue identities; fixture symbols cannot manufacture equivalence."""

import pytest

from quantaris.adapters.base import Market
from quantaris.assets import identify
from scripts.probe_exchanges import verified_overlap_counts


@pytest.mark.parametrize("venue", ["coinbase", "binance_us", "kraken", "gemini", "bitstamp"])
@pytest.mark.parametrize("symbol", ["BTC", "ETH", "DOGE", "LTC", "USD", "USDT", "USDC"])
def test_reviewed_common_identities_have_named_primary_sources(venue, symbol):
    identity = identify(venue, symbol, symbol)
    assert identity.verified
    assert identity.identifier == identify("coinbase", symbol).identifier
    assert identity.source_url.startswith("https://")
    assert "transfer network compatibility unverified" in identity.scope


@pytest.mark.parametrize(
    "native,symbol",
    [
        ("XXBT", "BTC"),
        ("XBT", "BTC"),
        ("XETH", "ETH"),
        ("XLTC", "LTC"),
        ("XXDG", "DOGE"),
        ("XDG", "DOGE"),
        ("XXRP", "XRP"),
        ("XXLM", "XLM"),
        ("ZUSD", "USD"),
        ("ZEUR", "EUR"),
        ("ZGBP", "GBP"),
    ],
)
def test_kraken_documented_native_aliases_are_explicit_and_consistent(native, symbol):
    identity = identify("kraken", native, symbol)
    assert identity.verified
    assert identity.identifier == identify("coinbase", symbol).identifier
    assert not identify("coinbase", native, symbol).verified
    assert not identify("kraken", native, "UNRELATED").verified


def test_venue_membership_is_not_inferred_from_other_venues_or_ticker_equality():
    assert all(identify(venue, "ADA").verified for venue in ("coinbase", "binance_us", "kraken", "bitstamp"))
    assert not identify("gemini", "ADA").verified  # absent official named listings and public symbol catalog
    assert not identify("gemini", "XLM").verified
    assert not identify("binance_us", "EUR").verified
    assert not identify("new_venue", "BTC").verified
    assert not identify("kraken", "XBT", "ETH").verified
    assert not identify("kraken", "XETH", "BTC").verified
    assert identify("kraken", "xxdg", "doge").verified


@pytest.mark.parametrize(
    "symbol", ["UNKNOWN", "WBTC", "CBBTC", "STETH", "WETH", "ETH2", "XETH.S", "ETH.F", "SOL.S", "XXBTC"]
)
def test_wrapped_staked_unknown_and_invented_aliases_remain_quarantined(symbol):
    identities = [identify(venue, symbol, "BTC") for venue in ("coinbase", "kraken", "gemini")]
    assert all(not item.verified for item in identities)
    assert len({item.identifier for item in identities}) == 3


def test_fiat_and_stablecoins_remain_three_distinct_economic_identities():
    assert len({identify("coinbase", ticker).identifier for ticker in ("USD", "USDT", "USDC")}) == 3


def test_probe_overlap_counts_use_verified_base_and_quote_identities():
    markets = [
        Market(venue, f"{base}-{quote}", base, quote)
        for venue in ("coinbase", "kraken")
        for base, quote in (("UNKNOWN", "USD"), ("BTC", "USD"), ("ETH", "USDT"))
    ] + [Market("gemini", "BTC-USDC", "BTC", "USDC")]
    assert verified_overlap_counts(markets) == {"coinbase": 2, "kraken": 2, "gemini": 0}
    assert verified_overlap_counts(
        [Market(venue, "UNKNOWN-USD", "UNKNOWN", "USD") for venue in ("coinbase", "kraken")]
    ) == {"coinbase": 0, "kraken": 0}
