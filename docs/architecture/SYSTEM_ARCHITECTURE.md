# System architecture

Status: selected Phase 1 design. Current implementation/verification is in PROJECT_STATUS.md and test evidence; ADR 0001 explains stack choice.

Public official exchange endpoints -> public adapters -> ingestion/validation -> exact normalized books and SQLite history -> read-only versioned API -> local same-origin dashboard. Health and latency measurements feed the same API.

Adapters own venue symbols, request/subscription shape and protocol sequences. Domain owns exact values and book validity. Collector owns lifecycle, recovery, ordering and metrics. Store owns transactional persistence, retention and replay records. API serializes immutable views; dashboard renders verified public data and explicit unavailable states. No layer owns order submission.

One process limits synchronization and deployment burden. Shared updates must be atomic so API readers never see partial batches. Avoid blocking I/O in the event loop; bound queues, message sizes, retries and retained history. A connected transport can contain stale/invalid data.

Future user/account/strategy/risk/credential ownership boundaries are reserved conceptually. Service extraction must preserve versioned event contracts. Customer identity, billing, hosted multi-tenancy and authenticated execution are deferred.
