# QUANTARIS — EXCHANGE EXPANSION AND MARKET DISCOVERY DIRECTIVE

The primary objective of Quantaris is to generate sustainable net profits through cryptocurrency arbitrage across multiple exchanges.

Initially, I will operate Quantaris privately using my personal capital. Commercialization will occur only after demonstrating sustainable realized profitability.

Prioritize exchange coverage, market discovery, data reliability and measurable trading opportunities over unnecessary infrastructure complexity.

## 1. Expand exchange connectivity

Preserve the existing Coinbase Advanced Trade and Binance.US integrations.

Research, implement and verify additional eligible public market data integrations, prioritizing:

- Kraken.
- Gemini.
- Bitstamp.
- Crypto.com Exchange.

Additionally, evaluate:

- OKX.
- Bitfinex.
- Bybit.
- KuCoin.
- Gate.io.
- MEXC.
- Bitrue.
- Other reputable cryptocurrency exchanges with meaningful spot market liquidity.

Verify current US and California eligibility, public API terms and future trading API availability using official exchange documentation.

Do not bypass geographic or contractual restrictions.

Maintain restricted exchanges as disabled.

Target at least five operational eligible exchanges, preferably more where justified by liquidity, market overlap and integration reliability.

## 2. Public API connectivity

Use unauthenticated public REST and WebSocket APIs wherever supported.

Do not request private API keys during Phase 1.

Do not require exchange account creation merely to collect public market data.

Implement:

- Public market discovery.
- Trading pair discovery.
- Real-time bid and ask prices.
- Order-book snapshots.
- Incremental order-book updates.
- Market trading volume.
- Trade streams.
- Market status.
- Asset metadata.
- Trading precision.
- Minimum order sizes.
- Exchange connectivity monitoring.
- Latency measurement.
- Rate-limit management.
- Automatic reconnection.
- Order-book recovery.

Use WebSocket streams for real-time data wherever appropriate.

## 3. Dynamic market discovery

Do not restrict Quantaris to Bitcoin, Ethereum or a hardcoded list of cryptocurrencies.

Automatically discover supported spot trading pairs from each exchange.

Maintain a normalized market catalog across all connected exchanges.

Identify:

- Cryptocurrencies available on multiple exchanges.
- Common trading pairs.
- Different quote currencies.
- Stablecoin conversion markets.
- Market liquidity.
- Trading volume.
- Order-book depth.
- Bid-ask spreads.
- Market data freshness.
- Trading restrictions.

Implement configurable market subscription management.

Respect exchange rate limits and WebSocket subscription limits.

Do not subscribe indiscriminately to thousands of markets without evaluating resource consumption and market relevance.

## 4. Market selection

Establish configurable market selection criteria based on:

- Cross-exchange availability.
- Trading volume.
- Executable liquidity.
- Order-book depth.
- Bid-ask spread.
- Data reliability.
- Exchange eligibility.
- Trading fees.
- Minimum order requirements.
- Available conversion markets.

Include smaller cryptocurrencies when justified by measurable liquidity and potential trading opportunities.

Do not assume larger price discrepancies necessarily represent profitable arbitrage.

## 5. Trading fee research

Collect publicly available spot trading fee schedules for each eligible exchange.

Maintain:

- Maker fees.
- Taker fees.
- Volume-based fee tiers.
- Trading pair-specific fees.
- Promotional fee restrictions.
- Conversion fees.
- Public withdrawal and network fee information where available.

Record the source and verification date.

Distinguish publicly advertised fees from actual account-specific fees.

Use conservative fee assumptions appropriate for a new customer with approximately $1,000 of total trading capital.

Do not assume institutional trading discounts.

## 6. Financial normalization

Normalize assets, currencies and trading pairs across exchanges.

Do not assume USD, USDT and USDC are interchangeable.

Do not assume identical ticker symbols represent identical assets.

Maintain explicit conversion relationships and asset identities.

Prepare the market data foundation for future:

- Cross-exchange arbitrage.
- Triangular arbitrage.
- Multi-leg arbitrage.
- Inventory-based arbitrage.
- Conversion-aware profitability analysis.

## 7. Dashboard enhancements

Display:

- Connected exchanges.
- Restricted exchanges.
- Exchange connectivity status.
- Discovered trading pairs.
- Actively monitored trading pairs.
- Overlapping markets.
- Market liquidity.
- Order-book depth.
- Bid-ask spreads.
- Exchange latency.
- Data freshness.
- Public fee information.
- Market data throughput.
- Operational errors.

Clearly distinguish discovered markets from actively subscribed markets.

Do not display fabricated profits or claim that price discrepancies are executable arbitrage opportunities.

## 8. Verification

For every implemented exchange, provide:

- Official API documentation references.
- Eligibility assessment.
- Integration status.
- Successful public connectivity evidence.
- Order-book reconstruction tests.
- Exchange-specific protocol tests.
- Reconnection and recovery tests.
- Rate-limit handling tests.
- Market discovery results.
- Number of available spot markets.
- Number of overlapping markets.
- Number of actively monitored markets.
- Observed latency.
- Known limitations.

Perform extended reliability testing and document the actual test duration.

Continue autonomously within Phase 1.

Preserve existing verified work.

Do not request private exchange credentials.

Do not submit real orders.

Do not initiate financial transactions.

Do not proceed to Phase 2 without authorization.

The immediate objective is to establish sufficiently broad, reliable market coverage to determine whether Quantaris can discover genuine, executable and profitable arbitrage opportunities in the next phase.