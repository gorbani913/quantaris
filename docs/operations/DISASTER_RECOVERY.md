# Disaster recovery

Recovery priorities: retain the no-trading boundary, preserve source/config/evidence, recover consistent event history, then restore current public feeds and monitoring. There is no live exposure/order reconciliation in Phase 1 because execution is absent.

Recreate environment from Git plus pinned manifests. Restore a separately validated SQLite backup only if compatible. If history is corrupt, preserve evidence and use a new local database rather than silently trusting damaged events. Confirm ignored data paths and free disk.

Start in MARKET_DATA_ONLY on loopback. Historical snapshots remain non-live until fresh venue synchronization; surface unavailable/restricted venues. Verify health, persistence, freshness and clean shutdown. Record incident timeline and recovery result.

Recovery-time and data-loss objectives are open operational measurements, not promised service levels. Future private trading recovery needs separate reconciliation and authorization design.
