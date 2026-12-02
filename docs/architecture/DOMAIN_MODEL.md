# Domain model

| Concept | Invariant |
| --- | --- |
| Exchange | Stable identity; protocol owned by adapter |
| Asset/pair | Explicit base and quote; wrapped/pegged assets are not assumed equivalent |
| Market | Venue symbol, pair, status and supplied precision/filter metadata; unknown stays unknown |
| Price | Finite positive Decimal from text |
| Quantity | Finite nonnegative Decimal; zero deletes a delta level |
| Book event | Venue/symbol, snapshot or delta, exact levels, source/receive time and available sequence |
| Order book | Bid/ask maps, synchronization state, accepted sequence and receive time |
| Health | Connectivity, freshness, errors/reconnects and observation timestamp |
| Latency | Monotonic duration and measurement kind; never public-data execution latency |
| Stored event | Versioned normalized payload with lineage |

Apply batches atomically. Invalid input cannot partially mutate state. Duplicate and gap behavior must follow venue protocol. Recovery invalidates output until synchronization. Stored startup data is historical, not live.

Balances, fees, positions, P&L and cost basis remain deferred contracts. Future exact amount types retain currency and rounding context.
