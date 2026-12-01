# Monitoring

Observe application health separately from venue health and book validity. A healthy API does not prove an exchange is connected, synchronized or fresh.

Required observations: mode/source; venue connect/reconnect/error state; discovered markets; last receive time; book validity/staleness; accepted message count/throughput; REST round-trip, WS handshake and internal processing latency; P50/P95/P99 with sample semantics; process CPU/RSS, database bytes and disk availability.

Use monotonic clocks for durations and UTC for provenance. Source-to-local arrival difference is only an estimate affected by clock skew and exchange timestamp semantics; unavailable must stay unavailable. Public RTT is never order execution latency. Do not compare percentiles from different windows without labeling.

Alert on stale/invalid books, repeated reconnects, restricted access, persistence failure and low disk. Synthetic source is visually explicit. Actual endpoints/metrics schema and measured results are in API source/status and test/benchmark evidence.
