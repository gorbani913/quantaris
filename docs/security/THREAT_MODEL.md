# Threat model

Scope: local single-user public market data process, loopback API/dashboard, local SQLite, dependency/build chain and GitHub delivery. No private credentials, execution or customer data is authorized.

| Threat/boundary | Impact | Required mitigation |
| --- | --- | --- |
| Malformed/oversized exchange payload | Crash, memory exhaustion, false book | Typed finite validation, bounded payload/work, venue isolation |
| Gaps/replay/out-of-order feed | Misleading market state | Protocol-specific continuity, invalidation, resnapshot and freshness |
| Untrusted market text rendered as HTML | Script injection/local data access | Text-safe DOM rendering, same-origin assets, restrictive headers |
| API exposed beyond loopback/DNS rebinding | Unauthenticated local service exposure | Loopback bind, host/origin validation, no broad CORS |
| Supply-chain/CI token abuse | Malicious code or repository compromise | Locked dependencies, SHA-pinned Actions, least privilege, no PR secrets |
| Accidental mode/credential expansion | Unauthorized financial activity | Fail-closed mode and absent execution/private transports |
| Database corruption/disk exhaustion | Lost history or stalled ingestion | Transactions, retention, error visibility, consistent backups |
| Misleading fixture/metric labeling | False operational confidence | Explicit source labels, sample semantics, unavailable states |

Residual risk: public venues may disconnect or restrict access; local malware and the privileged workstation user are outside application isolation. No hosted authentication or tenant isolation is implemented. Review reports and executed security tests determine actual mitigation evidence.
