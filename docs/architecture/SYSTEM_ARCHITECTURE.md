# Current market-data architecture

Phase 1 continues the verified foundation; ADR0004 supersedes any interpretation that an absent Rust executable alone determined the long-term design.

Public venue adapters own discovery, symbols, native trading constraints, protocol continuity/checksums, tickers and trades. TLS/public endpoints are fixed, input sizes bounded and nonfinite/extreme decimal inputs rejected. Restricted venues never connect. Canonical identity is an explicitly reviewed per-venue registry with primary evidence; unknown/native/wrapped assets remain venue-scoped. Quote currencies are never implicitly converted.

Async receive tasks feed a bounded count/byte ingress queue. One ordered executor owns mutable books, atomic validation and periodic publication of dirty views (including the final delta of a quiet stream). Retired subscriptions free full-depth state. API readers see immutable cached versions with receive/source timestamps, freshness and durability; expensive JSON/history work runs outside the receive loop. A separate bounded history thread batches commits, acknowledges durability and signals capacity credits without blocking networking. Disk/queue failures are visible and fail closed.

Market discovery is broad; subscriptions are bounded. Selection uses verified same-quote overlaps, explicit quote preferences, known venue volume and a separately labeled same-canonical-pair public-volume reference. The reference is only a relevance proxy; unknown local volume stays unknown. Only selected markets receive paced optional ticker enrichment. Slow/unavailable metadata cannot prevent book startup. No strategy, fee-aware arbitrage detector or order executor is implemented.

SQLite schema 3 keeps normalized event schema 2, legacy event schema 1, snapshot checkpoints and a persistent cursor counter. Retention anchors permit deterministic historical reconstruction; file-backed readers and backups use independent WAL connections so historical CPU work does not hold the writer mutex. Restore never overwrites an existing target. Capacity/compaction limitations remain explicit in operations docs.

One native local service, one ordered book executor and one history worker keep deployment and ownership simple. No microservices, broker, Kubernetes, cloud deployment or GPU dependency. Domain/event/adapter and HistoryStore interfaces permit measured future replacement of CPU-critical components or storage without rewriting API/strategy contracts. Future identity/credential/risk/subscription services remain reserved boundaries, not dormant implementations.

The local API/dashboard binds only to loopback, with strict response headers and absent financial actions. Source mode is public or explicitly labeled fixture. GitHub Free hooks/CI/merge audits are provider-neutral compensating controls, not server protection. Native independent reviews and owner policy approval are separate mechanisms.
