# Monitoring semantics and operating limits

Observe API health, venue connection, individual book synchronization/freshness and durability separately. /api/v1/status includes active markets, message/error/reconnect counters, metadata errors, monotonic latency percentiles, cached book status, ingress/writer queue depth/bytes/high-water, committed events, rejected events, capacity and process resource observations. /metrics supplies a smaller counter/gauge subset.

Rest_latency_ms currently measures the public discovery operation as implemented by the venue adapter, which can include many paced requests; Gemini's approximately3minute value is not one request's network RTT. WS connection duration is handshake time. Per-venue/internal processing excludes asynchronous durable commit. Ingress-to-book and writer latency distributions have their own scopes. Do not present any of these as order execution latency.

Source-to-local arrival offsets in public evidence show approximately4seconds of host/source skew. Source timestamp semantics also differ by venue. Monotonic internal/round-trip measurements remain usable; absolute cross-venue timing and future executable arbitrage require a verified clock-quality assessment first. No host clock settings were changed or elevated time-sync service enabled.

Alert on invalid/stale books, repeated recovery, writer error, rejected/dropped events, low free space, physical history budget and sustained queue growth. Restricted venues remain visibly restricted. Published books may precede commit and must retain their durability flag. Live counters do not substitute for persisted-history integrity checks.

[Pipeline benchmarks](../testing/PIPELINE_BENCHMARK_RESULTS.json) distinguish offered100/1000/5000/10000events/s from lower achieved HDD throughput. Check API responsiveness, drain consistency and no data loss along with throughput. [ADR0004](../architecture/adr/0004-isolated-local-market-pipeline.md) defines sustained p99/queue/capacity triggers before increasing subscriptions or selecting a different backend/runtime.

Public tests are minutes long and their exact durations, error counts and source-change caveats are recorded. They are not day-long uptime, executable profitability or capacity guarantees. The final deployed-service observation additionally records per-venue any-fresh and all-active-books-fresh fractions. Use actual measurement windows; do not compare unlike percentile windows or suppress recoveries.
