# Data architecture

Selected storage is SQLite normalized public event history. Store Decimal as text rather than REAL. Preserve venue, venue symbol, event type, schema version, available sequence, source timestamp and UTC receive timestamp. Distinguish fixtures from live public input.

Persist validated events in transactions. Observe failures; do not report durability before commit. Replay requires a snapshot and valid ordered subsequent deltas. Reject unknown schemas/discontinuities. Restarted records cannot establish live freshness.

Retention is configurable; delete only events older than the cutoff and bound work. Keep local databases/datasets out of Git. Stop service or use SQLite online backup for consistent backups; copying an active database while omitting WAL is unsafe.

Size history using measured event bytes x measured events/sec x retention duration, plus indexes/WAL overhead. This formula is not a capacity result. Revisit database choice with measured operational evidence.
