"""Explicit spot-asset identity registry; unknown tickers never join across venues."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AssetIdentity:
    identifier: str
    verified: bool
    source_url: str | None
    scope: str = "spot asset only; transfer network compatibility unverified"


# Explicit reviewed economic identities, not a general ticker-equivalence algorithm.
# Venue instruments must still be spot instruments from their official catalogs.
_IDENTITIES = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "USD": "fiat-usd",
    "EUR": "fiat-eur",
    "GBP": "fiat-gbp",
    "USDT": "tether-usdt",
    "USDC": "circle-usdc",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "SOL": "solana",
    "LTC": "litecoin",
    "XRP": "xrp-ledger",
    "LINK": "chainlink",
    "DOT": "polkadot",
    "BCH": "bitcoin-cash",
    "XLM": "stellar",
    "AVAX": "avalanche",
    "ATOM": "cosmos-hub",
    "UNI": "uniswap",
}
# Every venue has a separately reviewed allowlist. Adding a global identity never
# admits that ticker on another venue. Named primary evidence/date are retained in
# docs/exchanges/ASSET_IDENTITY_EVIDENCE.md (verified 2026-12-01).
_COINBASE = "https://api.coinbase.com/api/v3/brokerage/market/products?product_type=SPOT&limit=1000"
_BITSTAMP = "https://www.bitstamp.net/api/v2/currencies/"
_KRAKEN = "https://support.kraken.com/articles/360000678446-cryptocurrencies-available-on-kraken"
_KRAKEN_FIAT = "https://support.kraken.com/articles/360000380726-explanation-of-fiat-currency"
_KRAKEN_ALIAS = "https://support.kraken.com/articles/360001206766-bitcoin-currency-code-xbt-vs-btc"
_BINANCE = "https://www.binance.us/price"
_BINANCE_FIAT = "https://support.binance.us/en/articles/10582064-binance-us-resumes-usd-services-a-2025-guide"
_GEMINI = "https://support.gemini.com/hc/en-us/articles/115005868106-What-cryptos-are-supported-on-the-Gemini-Exchange"
_GEMINI_FIAT = "https://support.gemini.com/hc/en-us/articles/360000032663-Does-Gemini-support-fiat-currencies-other-than-USD"

# Literal per-venue memberships, not a copy of _IDENTITIES or a discovered ticker
# intersection. Gemini ADA/XLM and Binance.US EUR/GBP remain unverified here.
_REVIEWED = {
    "coinbase": (
        "BTC ETH USD EUR GBP USDT USDC ADA DOGE SOL LTC XRP LINK DOT BCH XLM AVAX ATOM UNI",
        _COINBASE,
    ),
    "bitstamp": (
        "BTC ETH USD EUR GBP USDT USDC ADA DOGE SOL LTC XRP LINK DOT BCH XLM AVAX ATOM UNI",
        _BITSTAMP,
    ),
    "kraken": (
        "BTC ETH USDT USDC ADA DOGE SOL LTC XRP LINK DOT BCH XLM AVAX ATOM UNI",
        _KRAKEN,
    ),
    "binance_us": (
        "BTC ETH USDT USDC ADA DOGE SOL LTC XRP LINK DOT BCH XLM AVAX ATOM UNI",
        _BINANCE,
    ),
    "gemini": (
        "BTC ETH USDT USDC DOGE SOL LTC XRP LINK DOT BCH AVAX ATOM UNI",
        _GEMINI,
    ),
}
# (venue, exact native identifier) -> (reviewed normalized symbol, primary source).
_MAPPINGS = {
    (venue, symbol): (symbol, source)
    for venue, (symbols, source) in _REVIEWED.items()
    for symbol in symbols.split()
}
_MAPPINGS.update(
    {
        ("kraken", "USD"): ("USD", _KRAKEN_FIAT),
        ("kraken", "EUR"): ("EUR", _KRAKEN_FIAT),
        ("kraken", "GBP"): ("GBP", _KRAKEN_FIAT),
        ("binance_us", "USD"): ("USD", _BINANCE_FIAT),
        ("gemini", "USD"): ("USD", _GEMINI_FIAT),
        ("gemini", "EUR"): ("EUR", _GEMINI_FIAT),
        ("gemini", "GBP"): ("GBP", _GEMINI_FIAT),
        ("kraken", "XBT"): ("BTC", _KRAKEN_ALIAS),
        ("kraken", "XXBT"): ("BTC", _KRAKEN_ALIAS),
        ("kraken", "XETH"): ("ETH", _KRAKEN_ALIAS),
        ("kraken", "XLTC"): ("LTC", _KRAKEN_ALIAS),
        ("kraken", "XDG"): ("DOGE", _KRAKEN_ALIAS),
        ("kraken", "XXDG"): ("DOGE", _KRAKEN_ALIAS),
        ("kraken", "XXRP"): ("XRP", _KRAKEN_ALIAS),
        ("kraken", "XXLM"): ("XLM", _KRAKEN_ALIAS),
        ("kraken", "ZUSD"): ("USD", _KRAKEN_ALIAS),
        ("kraken", "ZEUR"): ("EUR", _KRAKEN_ALIAS),
        ("kraken", "ZGBP"): ("GBP", _KRAKEN_ALIAS),
    }
)


def identify(exchange: str, asset: str, normalized: str | None = None) -> AssetIdentity:
    native = asset.upper()
    unknown = AssetIdentity(f"venue:{exchange}:{native}", False, None)
    mapping = _MAPPINGS.get((exchange, native))
    if mapping is None:
        return unknown
    symbol, source = mapping
    # A supplied normalized ticker cannot contradict its documented native ID.
    if normalized and symbol != normalized.upper():
        return unknown
    return AssetIdentity("asset:" + _IDENTITIES[symbol], True, source)
