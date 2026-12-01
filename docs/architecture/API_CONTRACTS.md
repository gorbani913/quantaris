# API contracts

Phase 1 exposes a versioned read-only same-origin API. Generated OpenAPI is the executable route/schema contract; verify exact route names against source and current status. Contract tests detect unintended drift.

Resources include mode/safety, application health, venue connectivity/capabilities, discovered markets, books with synchronization/freshness, measured latency/throughput/errors, process/storage metrics and alerts. Unsupported/unmeasured values must be null/absent with reason, not fabricated zero.

Financial values serialize as decimal strings; timestamps explicitly use UTC. Include observation time. Separate connected, synchronized, stale, invalid, restricted and unavailable. Validate venue/symbol selectors and bound result limits. Never expose secrets or raw sensitive diagnostics.

No order, cancellation, transfer, withdrawal, balance or mode mutation routes exist in Phase 1. Live public probes are separate from deterministic contract tests.
