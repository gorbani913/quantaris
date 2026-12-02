# Public spot fees and costs

Primary-source review2026-12-01. Values are advertised rates or explicitly unknown, not account-specific confirmation. Capital of about1000USD is not monthly trading volume and does not justify institutional/balance discounts. Rates in code are exact fractions, not percentages; no profitability or strategy calculation is implemented.

| Venue | Retail conservative maker / taker | Source and qualification |
| --- | --- | --- |
| Coinbase Advanced | Unknown / unknown | [Official Advanced fees](https://help.coinbase.com/en/coinbase/trading-and-funding/advanced-trade/advanced-trade-fees) directs current tier/rates to signed-in fee page. Do not substitute Coinbase institutional Exchange schedule or stale promotional figures. No credentials requested. |
| Binance.US |0% /0.02% (0 /0.0002) | [Official fees](https://www.binance.us/fees) explicitly states standard spot rate; BNB/USD Tier0 taker0.01% is a pair exception. No BNB5% payment discount or500millionUSD volume tier assumed. |
| Kraken Pro |0.40% /0.80% (0.004 /0.008) | [Current published Pro fee table](https://www.kraken.com/pro/fees), tier1 zero-volume/assets threshold. Older remembered0.25/0.40 rates are not used. Stablecoin/FX/pair tables differ. |
| Gemini API |0.60% /1.20% (0.006 /0.012) | [September2026 ActiveTrader/API schedule](https://www.gemini.com/fees/activetrader-fee-schedule), lowest retail tier. Higher volume/assets tiers excluded; specified stablecoin pairs differ. |
| Bitstamp | Unknown / unknown | [Official fee schedule](https://www.bitstamp.net/fee-schedule/) returned bot shell; no third-party numbers silently substituted. |
| Restricted/pending venues | Unknown, disabled | Research is not an operational fee or eligibility approval. |

Pair-specific/promotional rates require their own source/date/scope before future use. Published stablecoin conversion rates do not establish USD, USDT, USDC parity. Public conversion/withdrawal costs remain separate from maker/taker fees.

Network and withdrawal schedules are mutable by asset/network/transaction. Binance.US [official fee page](https://www.binance.us/fees) explains variable crypto withdrawal pricing and separate ACH/wire/card costs. Kraken [official funding/withdrawal schedule](https://www.kraken.com/pro/fees) contains asset/method-specific tables. Gemini [fees hub](https://www.gemini.com/fees) and Bitstamp official schedule are references; no fixed transfer cost is assumed without an asset/network/current quote. Coinbase Advanced public fee guidance does not establish a transferable uniform network fee. No withdrawal, transfer or quote requiring authentication is called in Phase1.

FeeSchedule fields maker_rate, taker_rate, source_url, verified_at, assumption, account_specific=false, limitations are exposed by adapters; unknown is null. These are monitoring metadata. Future executable profitability requires actual account fees, every leg, conversions, depth, rounding, slippage, inventory, rebalancing/transfer costs and authorized risk/execution review.
