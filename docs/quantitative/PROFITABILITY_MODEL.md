# Profitability model

Status: proposed future model; Phase 1 supplies valid public data only.

Future net value = same-currency sale proceeds - purchase cost - per-leg fees - slippage/latency reserve - allocated rebalancing/transfer costs. All terms require documented units, pricing time, fee tier/currency, depth, inventory and rounding. Cross-currency opportunities require explicit conversions rather than equating stablecoins.

Reject stale, unsynchronized, insufficient-depth, below-minimum, unavailable-inventory or unknown-fee opportunities. Separate theoretical, simulated and realized results. Realized P&L requires actual execution and accounting evidence; Phase 1 has none.

Validation will include fee-on-base/quote/third-token cases, lot/tick truncation, depth exhaustion, partial execution, unmatched exposure and delayed quotes. No detector/ranker or financial result is authorized in Phase 1.
