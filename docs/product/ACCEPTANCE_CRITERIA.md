# Acceptance criteria

| ID | Measurable criterion | Required evidence |
| --- | --- | --- |
| AC-01 | Another agent reconstructs work from repository alone; roles and handoffs identify actual reviewers | Context-loading audit and 18 role definitions |
| AC-02 | Installed environment recorded; build and loopback startup/shutdown work | Versions, commands, actual outputs, ADRs |
| AC-03 | Non-market modes fail; financial/private API paths are absent | Configuration/security/API negative tests and independent review |
| AC-04 | Normalized public contract permits venue substitution and unsupported capabilities are explicit | Deterministic adapter contract tests |
| AC-05 | At least five operational public venues (Coinbase, Binance.US, Kraken, Gemini, Bitstamp) have dated official eligibility/protocol sources and actual discovery/book evidence; restricted and eligibility-pending candidates remain disabled | Exchange matrix, per-venue probes and public application artifacts; network availability is not private-account/California trading approval, and a DFPI application is not an issued license |
| AC-06 | Snapshot/delta correctness, finite precision, duplicates, gaps, stale/recovery are tested | Boundary/failure tests and independently inspected protocol |
| AC-07 | Isolated bounded persistence preserves accepted events, retention checkpoints/cursors and reconstructable historical lineage; disk thresholds, backpressure, backup/restore and failure drain are tested | SQLite integration/concurrency/restart/retention/reconstruction tests and measured storage growth; configured age/file limits are not guaranteed retention capacity |
| AC-08 | Durations distinguish REST/WS/processing, percentiles include sample semantics, resources are measured | Benchmark/probe outputs and metrics contract |
| AC-09 | Dashboard shows mode, venues, markets, books/freshness, measurements and alerts without fabricated financial data | API contract plus browser smoke/E2E |
| AC-10 | Meaningful deterministic checks pass and implemented core line coverage is >=85% | Test report, coverage command/output and revision |
| AC-11 | Feature PR links issue/requirements; latest-head CI/scanners and independent review are verified; compensating merge audit fails closed and the concrete controlled policy has explicit owner approval | Actual GitHub URLs/head/checks, native review provenance and owner decision; local hooks cannot substitute for server-enforced protection or fabricate GitHub approval |
| AC-12 | All forty conditions in the latest continuation section 26 are assessed PASS/PENDING/DEFERRED with evidence, blockers and risks; no pending mandatory condition is counted as passed | Authoritative [PHASE1_ACCEPTANCE.md](../project/PHASE1_ACCEPTANCE.md), final source/PR/CI references and independent source review |

A blocked condition is not verified functionality. Latest continuation and expansion directives supersede conflicting older acceptance rules. Final current-head remote CI/security evidence and explicit owner merge-policy approval remain mandatory pending gates until actually recorded. Acceptance must identify remaining operational risk; no automatic merge, Phase 2, private API, live trading or production authorization follows. Approximately $1,000 capital is research context, never a profitability or executable-capacity claim.
