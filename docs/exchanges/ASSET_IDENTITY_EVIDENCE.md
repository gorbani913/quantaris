# Spot asset identity audit

Verified 2026-12-01 by native process `/root/exchange_adapters`; source author of this bounded registry remediation, not its independent approver. Scope: economic spot-asset identity for public monitoring. Transfer networks, token contracts, bridge compatibility, account eligibility and permission to trade remain **unverified**. A mapping never asserts that a market is online or available to a California account. Runtime catalog status and jurisdiction assessment remain separate gates.

The former global 19-ticker registry admitted every known ticker on every known venue using broad API documentation URLs. It also omitted several real Kraken native identifiers. The implementation now requires an explicit reviewed `(venue, native identifier)` entry and rejects a contradictory normalized ticker. A future global identity or a newly discovered matching ticker does not add venue membership. No prefix removal, wrapper stripping, stablecoin equivalence or fuzzy name matching is performed.

## Primary evidence actually checked

| Key | Official source | Evidence and execution |
| --- | --- | --- |
| C | [Coinbase public products](https://api.coinbase.com/api/v3/brokerage/market/products?product_type=SPOT&limit=1000) | Actual unauthenticated HTTP 200; reviewed `base_currency_id/base_name` and `quote_currency_id/quote_name` for the 19 identities below. |
| B | [Bitstamp currencies](https://www.bitstamp.net/api/v2/currencies/) | Actual unauthenticated HTTP 200; reviewed `currency`, `name`, `type` for all 19. Returned network records are deliberately outside this registry's transfer scope. |
| K | [Kraken named asset list](https://support.kraken.com/articles/360000678446-cryptocurrencies-available-on-kraken) | Official name/code table, dated November 23, 2026; checked through web retrieval and ordinary HTTPS HTTP 200. [Assets metadata](https://api.kraken.com/0/public/Assets) actual HTTP 200 separately confirms native-key-to-`altname`, not human-readable names. |
| KA | [Kraken explicit native aliases](https://support.kraken.com/articles/360001206766-bitcoin-currency-code-xbt-vs-btc) | Official page dated November 2, 2026 specifies the exact X/Z aliases below; no general rule inferred from their prefixes. |
| KF | [Kraken fiat explanation](https://support.kraken.com/articles/360000380726-explanation-of-fiat-currency) | Official named USD/EUR/GBP definitions, separately from digital assets. |
| N | [Binance.US named price catalog](https://www.binance.us/price) | Actual HTTP 200; reviewed named table plus structured `FinancialProduct.name`, `alternateName`, and `identifier.propertyID=ticker` for the 16 admitted cryptos. This is Binance.US, not global Binance. |
| NF | [Binance.US USD services](https://support.binance.us/en/articles/10582064-binance-us-resumes-usd-services-a-2025-guide) | Official USD fiat service source; USD remains a fiat identity, separate from USDT/USDC. No EUR/GBP mapping inferred. |
| G | [Gemini supported named assets](https://support.gemini.com/hc/en-us/articles/115005868106-What-cryptos-are-supported-on-the-Gemini-Exchange) | Official current name/code list through web retrieval; cross-checked [October 23, 2026 disclosures](https://www.gemini.com/legal/supported-digital-assets-and-waiver-of-conflicts). Naming is evidence of identity, not a blanket trading-availability claim. |
| GF | [Gemini supported fiat currencies](https://support.gemini.com/hc/en-us/articles/360000032663-Does-Gemini-support-fiat-currencies-other-than-USD) | Official web retrieval names USD/EUR/GBP. Ordinary direct HTTPS returned 403 for this support page; that transport difference is recorded rather than bypassed. |

The ordinary HTTPS checks used `.venv/Scripts/python.exe`, `httpx.AsyncClient(timeout=25)`, `client.get(official_url)`, `raise/status inspection` and selected-field printing. They used no credentials, account endpoints, orders, proxy changes or geographic bypass. Source names were compared manually to the reviewed economic identities below; equality of ticker text alone was insufficient.

## Reviewed memberships

Each row describes one curated economic identity. A dash means quarantined for this bounded registry, not proof that the venue can never support the asset. Other discovered assets remain visible with a venue-scoped identity and cannot create verified overlaps by ticker equality.

| Symbol | Reviewed economic name | Coinbase | Bitstamp | Kraken | Binance.US | Gemini |
| --- | --- | --- | --- | --- | --- | --- |
| BTC | Bitcoin | C | B | K/KA | N | G |
| ETH | Ethereum / Ether | C | B | K/KA | N | G |
| USD | US dollar, fiat | C | B | KF/KA | NF | GF |
| EUR | Euro, fiat | C | B | KF/KA | - | GF |
| GBP | British pound sterling, fiat | C | B | KF/KA | - | GF |
| USDT | Tether / TetherUS | C | B | K | N | G |
| USDC | USD Coin / USDC | C | B | K | N | G |
| ADA | Cardano | C | B | K | N | - |
| DOGE | Dogecoin | C | B | K/KA | N | G |
| SOL | Solana | C | B | K | N | G |
| LTC | Litecoin | C | B | K/KA | N | G |
| XRP | XRP / Ripple | C | B | K/KA | N | G |
| LINK | Chainlink | C | B | K | N | G |
| DOT | Polkadot | C | B | K | N | G |
| BCH | Bitcoin Cash | C | B | K | N | G |
| XLM | Stellar / Stellar Lumens | C | B | K/KA | N | - |
| AVAX | Avalanche | C | B | K | N | G |
| ATOM | Cosmos | C | B | K | N | G |
| UNI | Uniswap | C | B | K | N | G |

Coinbase/Bitstamp/Kraken each have 19 reviewed normalized memberships; Binance.US and Gemini each have 17. Kraken additionally admits only the following 11 exact native spellings, whose documented chains terminate at the named asset: `XXBT -> XBT -> BTC`, `XETH -> ETH`, `XLTC -> LTC`, `XXDG -> XDG -> DOGE`, `XXRP -> XRP`, `XXLM -> XLM`, `ZUSD -> USD`, `ZEUR -> EUR`, `ZGBP -> GBP`. These chains are recorded as literal registry entries, not evaluated as a prefix algorithm. Current Kraken Assets metadata independently returned these same `altname` links, with ordinary ETH/LTC/DOGE/BTC normalized memberships supported by the official named list and BTC alias explanation.

**Removed unverified claims:** Gemini ADA and XLM, Binance.US EUR and GBP. Gemini ADA was absent from both named primary lists; actual `GET https://api.gemini.com/v1/symbols` returned HTTP 200 and zero ADA-prefixed symbols. No Coinbase, Kraken or Binance listing can supply missing Gemini identity evidence. This corrects a synthetic catalog test's former invented Gemini ADA membership. Gemini's legal disclosure and support pages can differ on current trading flags (for example custody-only historical listings); registry naming does not override the adapter's native market status.

**Explicit quarantine:** WBTC, cbBTC, WETH, stETH, ETH2, Kraken `.S`/`.F` suffixes and other wrapped/staked/receipt assets are not identified as BTC or ETH. They require separately reviewed distinct identities before any future admission. USD, USDT and USDC are three different identifiers; their quote books are never collapsed. Multi-network availability on an official page does not establish cross-venue transfer compatibility.

## Probe evidence correction and checks

`scripts/probe_exchanges.py` now calculates `overlapping_markets_count` through the same canonical `build_catalog` used by the application, considering both reviewed base and quote identities. `raw_symbol_overlap_count` separately labels the unverified ticker-string intersection. Identical UNKNOWN tickers cannot increase the verified count. Earlier `EXPANSION_CONNECTIVITY_RESULTS.json` was generated with the old raw-symbol counter: its historical `overlapping_markets_count` values are **raw text overlap only**, not reviewed economic-pair evidence; the original historical file is preserved. The public browser's application catalog used the canonical runtime registry, although its earlier mappings predate this stricter audit. Final runtime evidence must be rerun after this source change.

Executed deterministic check: `.venv/Scripts/python.exe -m pytest tests/test_asset_registry.py tests/test_adapters.py tests/test_adapters_expansion.py -q` -> **194 passed in 20.21s**. This includes explicit native aliases and mismatches, venue-specific quarantine, wrapped/staked isolation, quote separation, and UNKNOWN probe-overlap regression. It also covers the independent review's separate shared trade/ticker boundary remediation: all five adapters reject invalid available financial values; trades require positive exact price and quantity, ticker volumes allow exact zero, unavailable ticker fields remain None, and int64 timestamps reject malformed values. Core exact-decimal rules are reused through safe local imports at dataclass construction. Independent source approval remains the Orchestrator/final reviewer's task; this author does not self-approve.
