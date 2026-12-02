"""Explicit Phase1 public adapter registry; restricted venues remain disabled."""

from .binance_us import BinanceUSAdapter
from .bitstamp import BitstampAdapter
from .bitrue import BitrueAdapter
from .coinbase import CoinbaseAdapter
from .gemini import GeminiAdapter
from .kraken import KrakenAdapter

PUBLIC_ADAPTERS = {
    cls.exchange: cls
    for cls in (CoinbaseAdapter, BinanceUSAdapter, KrakenAdapter, GeminiAdapter, BitstampAdapter)
}
RESTRICTED_ADAPTERS = {BitrueAdapter.exchange: BitrueAdapter}

# Research records do not create network adapters or authorize future trading.
DISABLED_CANDIDATES = {
    "crypto_com": "Pending current California entity/API terms verification; US retail availability is no longer categorically excluded",
    "okx_us": "US entity distinct from restricted global venue; regional public API adapter pending implementation/review",
    "gate_us": "US entity distinct from restricted global venue; public API adapter pending implementation/review",
    "okx_global": "Restricted for US users; never a fallback for OKX US endpoints",
    "gate_global": "Global terms exclude US; never a fallback for Gate US endpoints",
    "bybit": "Official service restrictions exclude United States",
    "kucoin": "Official terms and US account closure notice exclude United States",
    "mexc": "Official prohibited jurisdictions include United States",
    "bitfinex": "Official US-person policy prohibits services/site use",
}
