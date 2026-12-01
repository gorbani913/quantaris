# Acceptance criteria

| ID | Measurable criterion | Required evidence |
| --- | --- | --- |
| AC-01 | Another agent reconstructs work from repository alone; roles and handoffs identify actual reviewers | Context-loading audit and 18 role definitions |
| AC-02 | Installed environment recorded; build and loopback startup/shutdown work | Versions, commands, actual outputs, ADRs |
| AC-03 | Non-market modes fail; financial/private API paths are absent | Configuration/security/API negative tests and independent review |
| AC-04 | Normalized public contract permits venue substitution and unsupported capabilities are explicit | Deterministic adapter contract tests |
| AC-05 | Three initial venue statuses have dated official sources and actual available probe evidence | Exchange docs and live-public probe results or precise blockers |
| AC-06 | Snapshot/delta correctness, finite precision, duplicates, gaps, stale/recovery are tested | Boundary/failure tests and independently inspected protocol |
| AC-07 | Events persist across reopen, retention obeys cutoff and replay has lineage | SQLite integration/restart/retention tests |
| AC-08 | Durations distinguish REST/WS/processing, percentiles include sample semantics, resources are measured | Benchmark/probe outputs and metrics contract |
| AC-09 | Dashboard shows mode, venues, markets, books/freshness, measurements and alerts without fabricated financial data | API contract plus browser smoke/E2E |
| AC-10 | Meaningful deterministic checks pass and implemented core line coverage is >=85% | Test report, coverage command/output and revision |
| AC-11 | Feature PR links issue/requirements, CI/scanners pass, independent review complete, merge controls verified | GitHub URLs/settings/checks or blocked limitations |
| AC-12 | All 30 master Phase 1 conditions are satisfied or explicitly blocked with evidence and risks | Independently reviewed PHASE1_ACCEPTANCE.md |

A blocked condition is not verified functionality. Acceptance must identify remaining operational risk; no automatic Phase 2 authorization follows.
