# Backup and restore

Phase 1 history contains public data; configuration/source remain version-controlled and contain no private credentials. Choose a local backup destination outside Git and verify available storage.

For a consistent SQLite backup, stop collectors/service cleanly and copy the closed database, or use SQLite's online backup API. Do not copy only a live .sqlite3 while ignoring WAL. Record source path, timestamp, revision/schema compatibility, checksum and retention policy.

Restore to a separate local path first. Validate SQLite integrity, event count/range, decimal text and bounded retrieval before replacing active storage. Restored data is historical; reconnect and resnapshot before reporting live books. Preserve the original if integrity fails.

A restore procedure is not verified until executed and recorded in TEST_RESULTS.md. No destructive overwrite/migration is implied by this runbook.
