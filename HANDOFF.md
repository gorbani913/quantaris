# Agent handoff

## Dependency maintenance snapshot (owner-authorized PRs15?18)

Current source lock is WebSockets17.4 with project security minimum>=17.4,<18. The actual17.4candidate passed359full tests,97.70%domain line coverage, all8real-library loopback cases and10bounded public snapshot/delta/resubscription sessions across Coinbase, Binance.US, Kraken, Gemini and Bitstamp. Package consistency and locked advisory audit passed. No adapter implementation changes were needed. Review-time status: exact committed-source/current-head remote CI, owner sensitive approval, unchanged merge-gate, merge/main synchronization and deployment readback are **PENDING**. They must be executed and verified in [PR18](https://github.com/gorbani913/quantaris/pull/18); earlier Phase1CI is not evidence for this candidate. A later post-deployment status/handoff update must replace this pending snapshot with actual results.

Action PRs15,16,17 are **DEFERRED and unmerged**: independently reviewed official production-lock/shipped-bundle high-risk findings remain unresolved. No clean newer official release was verified. App Python scans do not clear upstream bundled JavaScript, and reported lock-only critical findings are not asserted as actual Ubuntu RCE. See [maintenance ledger](docs/project/DEPENDENCY_MAINTENANCE.md), [Action review](docs/testing/DEPENDABOT_ACTION_REVIEW.md) and [WebSocket compatibility](docs/testing/WEBSOCKETS_COMPATIBILITY.md).

The GitHub Engineering Governance Agent permanently owns weekly dependency triage, source/license/compatibility/security review, individual controlled decisions and revalidation against updated main. Existing weekly Dependabot configuration is retained; no new paid scheduler or unattended authority is claimed. The push guard recognizes only its configured pip/github_actions bot ecosystems for normal non-forced evidence commits while retaining main/deletion/non-FF/unknown safeguards. Merge eligibility/owner/independence/security rules are unchanged. Current batch authority does not approve all future sensitive/major updates or Phase2.

Old runtime collector/database is separate from stateless17.4testing; deployment must preserve existing history and verify actual installed version during owned-process restart. Its documented5GiBphysical budget is not seven-day capacity. No history purge, storage-limit relaxation, private API, order, live trading or Phase2 is authorized.


Read AGENTS.md, PROJECT_CONTEXT.md, PROJECT_STATUS.md, this file, the latest owner authorization, acceptance report, risks, current Git status and actual GitHub checks. Repository files and GitHub evidence are authoritative; no prior chat memory is required.

## Completed merge and verification

Phase1 PR14 is **MERGED** by the owner's conditional authorization. Approved head607d9c5a4485c5139a7fe54abb2180cdbe4fa164 became squash commit e706d586a5a52002f85675c296d6b30d0c306363 on main. The complete file tree equals the reviewed head. Local main was fast-forwarded and fresh-process startup verified. Original feature/13-phase1-continuation and review commits are preserved. Do not repeat implementation or try to merge closed PR14 again.

Before merging, root refreshed main and verified exact head, all current-head quality/security/browser checks, resolved blockers, secret/dependency results, current target and exclusive safe mode; unchanged merge_gate passed using actual owner-comment7330468069. The complete uninvolved review covers73canonical source/config/policy hashes. Evidence:
- [Actual merge, seven checks and original eligibility audit](evidence/governance/PR14_MERGE_RESULT.json).
- [Owner conditional authorization and future restrictions](docs/project/MERGE_AUTHORIZATION_RECORD.json).
- [Verbatim owner directive](docs/project/directives/PHASE1_MERGE_AUTHORIZATION.md).
- [Latest reviewed-head CI](https://github.com/gorbani913/quantaris/actions/runs/46776745959).
- [Postmerge fresh fixture/browser and public service verification](docs/testing/POSTMERGE_STARTUP_RESULTS.json).

Squash changes ancestry. evidence/governance/final-review.json remains immutable PR14historical provenance; its old reviewed ancestor is not a future PR's ancestor merely because bytes match. A future PR needs its own actual independent report/attestation, actual PR number and reachable reviewed checkpoint. Preserve the old feature branch, verify canonical bytes and obtain renewed real review; never weaken ancestry/report/source checks to reuse the old artifact.

## Operate locally

From D:\Quantaris use the locked Python3.13 environment and README:

    .\.venv\Scripts\python.exe -m quantaris

Use the printed URL; the verified running public service is http://127.0.0.1:8001/. Another Docker application owns8000. Never stop an unknown listener or use a historical PID without verifying executable, command line and application health. Do not start a second process on data/market.sqlite3. `--port 8001 --strict-port` requires that exact free port. Fixture tests must use isolated storage and explicit synthetic labels. Gemini's paced full discovery can take roughly three minutes.

Public service /healthz reports application=quantaris, MARKET_DATA_ONLY and live_trading_enabled=false. Fresh postmerge browser verification used a separate disposable fixture service; it did not duplicate exchange connections or alter the public database. Ctrl+C stops an interactive owned process; verify drain/cleanup diagnostics. Follow operations backup/restore and capacity procedures.

runtime.py and persistence.py contain implementations; engine.py and storage.py are compatibility exports. History is bounded, exact, checkpointed and historical/stale on replay. Discovery is broader than subscriptions. Same-pair reference volume is a relevance proxy, not local executable liquidity. USD/USDT/USDC and unknown identities remain separate.

## Remaining work boundaries

The authorized postmerge closeout is ordinary documentation/evidence only, tracked by issue19. It requires its own independently reviewed PR, exact-head CI and successful merge audit. No code, CI, dependency, gate, security, architecture or hash-bound policy edit is needed for this closeout. Once synchronized, stop at the Phase1 boundary and await a new owner task; Phase2 is not authorized.

Future PRs retain branches, tests, security, independent review and controlled validation. Financial, security and architectural changes require explicit owner approval; the actual PR14approval does not authorize another sensitive head or unrestricted future auto-merging. The repository remains private/Free with auto-merge disabled. Do not fabricate owner decisions or formal GitHub reviewer identities.

Residual risks: observed stale/recovery intervals; only minutes of live reliability evidence; five-GiBphysical storage ceiling versus much faster measured growth than seven-day capacity; physical SQLite compaction/rotation and backups; HDD/GIL/full-depth capacity; uncalibrated source clocks; unknown account fees/private eligibility/networks; bypassable Free-plan local controls; no power-loss/hardware-fault or production/SLO proof. See OPEN_ISSUES and the forty-condition report. No net profits or executable arbitrage have been demonstrated.

Actual roles/review processes and source provenance remain in AGENT_HANDOFFS. All Phase1 source work and335-test verification are retained. No private keys, orders, live trading, production release, customer activation or Phase2.
