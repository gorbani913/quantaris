# ADR 0004: Isolate market processing and persistence within one local service

Status: selected for the authorized Phase 1 continuation; implementation and measurements are recorded separately.

The original 70-test foundation is preserved. Real full-depth Coinbase snapshots and synchronous SQLite writes demonstrated that copying books, sorting views and committing on the networking event loop can delay unrelated feeds. Fifteen bounded subscriptions across five exchanges provide a more useful initial surface for a $1,000 research account than indiscriminate subscription to thousands of pairs.

Keep Python/FastAPI and public adapter contracts. Receive networking remains on asyncio; a bounded ingress queue feeds one ordered book-processing executor. Published views are cached and immutable to API readers. A separate bounded, batching SQLite writer owns durable commits; API/history/backup operations execute outside the networking loop. Queue exhaustion, disk thresholds and writer failure are observable and fail closed for affected books. No silent drop or unlimited buffering is permitted. Freshness and historical provenance remain distinct from durability.

Add a storage protocol, additive schema migration, periodic complete checkpoints, retention anchors and deterministic reconstruction. A storage backend migration must not change adapters, normalized events or future strategies. SQLite WAL remains the low-overhead local default. PostgreSQL offers concurrent transactional writers at operational cost; ClickHouse fits large append-only analytics but not this initial workstation; Parquet is a future analytical export rather than a live commit/recovery database.

Measure 100, 1,000, 5,000 and 10,000 target events/second, including achieved throughput, latency percentiles, API responsiveness, writer queue/capacity, storage growth and consistency. Targets are offered workloads, not capability claims. Migration triggers: sustained p99 ingress-to-book over 20ms at measured intended subscription load, ingress or writer queues above 75% for 60 seconds, or projected retained history above configured disk budget. Measure hardware and workload before choosing Rust or a different database.

This is one process with isolated workers, not a microservice deployment. Python preserves development velocity and existing verification; Rust may later replace the typed event/book port for CPU-bound throughput or stricter memory bounds. Both runtimes support TLS WebSockets, exact fixed-point/decimal arithmetic and concurrency; neither removes exchange sequencing, fees, network latency or inventory risk. Rust's ownership model and predictable allocation help latency/concurrency at the cost of toolchain/FFI/maintenance and slower iteration. The current choice is justified by bounded workload measurements and integration economics, not absence of Rust on PATH.

No strategy, risk limit, credential architecture, order execution or Phase 2 feature is introduced. The $1,000 capital value is planning context only, not a promised deployable balance or financial recommendation.

## Runtime alternatives by component

| Component | Python now | Rust later and adoption evidence |
| --- | --- | --- |
| TLS REST/WebSocket adapters | Existing asynchronous contracts, fast protocol iteration | Tokio ecosystem supports concurrency; adopt only if measured receive/parser contention matters |
| Ingestion and book reconstruction | Ordered worker, exact Decimal, bounded queues, cached views | Ownership/allocation control can improve CPU tail latency; profile representative full-depth workloads first |
| Arbitrage/financial calculations | Exact normalized events and depth metrics only; detector absent | Either language still needs precision/fee/inventory proofs; no execution or profitability advantage is presumed |
| Concurrent research/history | Isolated writer/read workers behind storage port | CPU analytics can use a separate measured boundary; no extra daemon during Phase1 |
| Future execution/risk | Interface boundary, no authenticated implementation | Rust may offer stronger compile-time ownership; language does not solve partial fills or account reconciliation |
| Memory and operations | One install/process, bounded data, actual RSS observed | Lower runtime overhead possible; second toolchain/FFI/deployment adds maintenance cost |

At the current HDD-bound offered-workload tests, achieved durable throughput is approximately2.0?2.1k events/s at the5000/10000target rates, not10000. Switching the book language would not remove that disk bottleneck. Increasing subscriptions requires full-depth live workload and queue/latency evidence, not this small synthetic book result. Minute-long feed observations and nonzero recovery counts are explicitly insufficient for an executable trading reliability claim.
