# Component design

Configuration validates safe mode, loopback deployment, selected public venues, timeouts and retention. Unsafe modes fail closed.

Public adapters discover markets and emit normalized snapshots/deltas. Transport is replaceable by deterministic fixtures; unsupported capabilities are explicit. Domain validates exact values and atomic book changes without network/database calls.

Collector supervises cancellation, reconnection/backoff, freshness, persistence and recovery. One unavailable venue must not stop healthy venues. Store persists versioned events transactionally and exposes bounded retention/replay. Metrics records counters and duration distributions with documented clock/sample semantics.

API reads snapshots; dashboard only renders public operational views. Dependency direction points inward to domain interfaces, never from domain to venue transport. Tests substitute network and clocks. Exact source files and verified capabilities are in current status.
