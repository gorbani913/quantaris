# Arbitrage mathematics

Status: deferred Phase 2 specification, not implemented opportunity detection or profitability evidence.

A future executable cycle starts with an explicit asset amount and applies each leg's depth-dependent conversion, fee currency/rate, precision rounding and minimum constraints. A cycle is positive only when the final amount in the same starting asset exceeds the starting amount after all costs and conservative execution assumptions.

For two venues, buying quantity q consumes cumulative ask depth and selling q consumes cumulative bid depth. Gross top-of-book spread alone is insufficient: mismatched inventory, quote currencies, transfer/rebalancing costs, latency, failed/partial legs and capacity affect realizability.

Use exact decimal/integer units and round quantities conservatively to venue lot sizes. Do not assert guaranteed profit or use last-traded prices as executable quotes. Independent quantitative/QA/security review and owner authorization are required before material financial methodology implementation.
