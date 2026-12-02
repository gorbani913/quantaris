# Public market history architecture

SQLite WAL is the selected local backend behind HistoryStore; exchange adapters and normalized events do not depend on SQLite. Database schema3 migrates the original events table additively and rejects future versions. Stored payload schema1/2 is distinct from database schema version. Exact prices/quantities use text. Preserve venue, native symbol, snapshot/delta kind, available sequencing, source timestamp and local receive timestamp.

Async receivers feed a bounded event/byte ingress queue. One ordered book executor applies validation; a separate bounded batching writer commits accepted events. Capacity credits provide backpressure. A queue admission is not a durability acknowledgment. Writer rejection/failure is visible and affected books fail closed. API history/reconstruction/online backup uses independent read-only WAL connections rather than the writer lock on file-backed databases.

Complete checkpoints every30seconds bound replay. Retention preserves the last snapshot before cutoff and all following events for a retained stream; fully expired inactive streams can be removed. Lifetime event-ID high-water is persisted separately, so pruning every row and restarting cannot reuse cursors. Reconstruction requires valid ordered history and remains historical/stale.

Defaults are a7day upper age policy,5GiB physical database/WAL budget and256MiB minimum free disk; these are independent ceilings, not a promise that7days fit. Replay is bounded by100000events/5seconds, export pages by32MiB. Transaction failure, future schema, malformed payload, stale cursor/replay baseline and capacity boundaries have regression coverage.

Deletion does not shrink SQLite's physical high-water footprint. Reaching the configured physical ceiling can therefore require verified backup/archive and a new database with the service stopped. There is no automatic indefinite compaction/rotation guarantee. Do not copy a running database without its WAL or run two processes on the same database.

Measured synthetic HDD throughput and actual live growth are recorded in [test evidence](../testing/TEST_RESULTS.md). Live growth samples are workload-specific; forecast bytes/event times sustained event rate times retention plus indexes/WAL and headroom. A5GiB ceiling can be reached well before7days at the selected feed rate. Capacity is deliberately bounded; long-term research collection requires an explicitly sized archive/rotation policy.

See [backup and restore](../operations/BACKUP_RESTORE.md) and [ADR0004](adr/0004-isolated-local-market-pipeline.md) for executable procedures, storage alternatives and migration triggers. No private account data or strategy output is collected.


Final deployed sample:63610880bytes physical growth in181.053seconds for84172committed events, approximately756bytes/event including this window's page/WAL effects. Extrapolation is approximately30.35GB/day,198GiB/seven days or4.2hours to5GiB. Recompute under representative load and retained anchors before increasing retention/budget; full snapshots and exchange traffic make a fixed bytes/event assumption approximate. See DEPLOYED_SERVICE_VERIFICATION and TEST_RESULTS for provenance.
