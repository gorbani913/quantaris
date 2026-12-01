# Independent code review standard

Every PR receives review independent of its author. Use native independent agents where available; record actual process and revision. A logical role label or self-review is not independence, and a native report is not a forged GitHub account approval.

Inspect functionality, exact financial values, atomicity, concurrency/cancellation, data integrity, exchange sequence/checksum semantics, freshness/recovery, resource bounds, error handling, security, performance, tests and documentation. Review changed code plus adjacent contracts and meaningful failure tests.

Each finding includes severity, file/line or symbol, trigger, consequence and actionable correction. Blocking high/critical defects prevent merge. Re-review remediation against the updated revision and identify remaining limits. Reports must not claim executed tests unless run.

When real independent review or required GitHub approval is unavailable, record it and require appropriate human review before sensitive merging. No synthetic approvals or reviewer identities.
