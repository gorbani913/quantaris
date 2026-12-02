# Remaining risks and operating constraints

Phase1 engineering and owner-authorized PR14merge are complete. Source blockers resolved, all seven owner conditions passed, exact-head CI/security and merge audit succeeded, local main synchronized and fresh startup verified. There is no Phase2 authorization.

| ID | Classification | Remaining risk / required handling |
| --- | --- | --- |
| C-O01 | Every-head gate | Each future PR needs exact current-head CI/security, independent review and passing controlled audit; after squash obtain a new reachable reviewed checkpoint |
| C-O02 | Future approval boundary | PR14owner decision is conditional/exact-head, not unrestricted future permission; financial, security and architectural changes require explicit owner approval |
| C-O03 | Free/private enforcement limit | Inspected protection403, hosted secret/push422 and reporting404; local hooks/audits are bypassable. Stay private/Free; no paid upgrade or scope expansion |
| C-O04 | Regional/private eligibility | Five public venues work; Bitrue stays disabled, other candidates need verified eligibility. Public access does not establish account trading clearance |
| C-O05 | Reliability | Minutes of public observations are not24/7SLO proof; individual books went stale and Bitstamp recovered. Stale/invalid data must remain unusable |
| C-O06 | Capacity/maintenance |5GiBphysical budget is independent of7day upper age. Short sample forecasts about30GB/day/4.2h toceiling; traffic varies. Monitor, consistent backup and safe archive/rotation before exhaustion; DELETE does not guarantee shrink |
| C-O07 | Recovery scope | Isolated abrupt child/WAL recovery, graceful startup/shutdown, replay and backup/restore passed; physical power-loss/hardware faults unproven. Existing backup/create race remains low-priority concurrent-maintenance limitation |
| C-O08 | Clocks/performance | About4second uncalibrated source/local skew; no one-way/execution latency. HDD/GIL/full-depth sustained workload and durability tails need measurement before scaling |
| C-O09 | Local process safety | Quantaris8001root/health verified; unrelated MaestroDocker8000 remains untouched. Verify current executable/health before PID reuse; no duplicate DB collector |
| C-O10 | Future financial/commercial scope | Actual account fees, transfers/networks, private execution/reconciliation, profits, legal/tax/commercial readiness unresolved; Phase2/live/private/production work unauthorized |

Issue19records the requested postmerge docs/evidence through an ordinary feature PR and independent/current-head gates. It does not change risk limits, financial behavior, security, architecture or policy bytes. Dependency bot PRs are separate work requiring assessment, not automatically authorized sensitive changes.

Preserved FINAL300s predates ranking; LIQUIDITY182s reports warmup source changes; DEPLOYED181s is its own frozen-source window and later display-label verification is separate. Never combine them into an invented uninterrupted run. Neither tests nor scans prove permanent absence of loss/vulnerabilities or profitability.


## Dependency-maintenance follow-up after PR18

- PR15/16/17remain open/status:deferred on independently reviewed upstream production security findings. Latest verified official releases did not resolve them. Updated Python/main and green appCI do not clear bundled JavaScript. Retained baseline Actions are not certified clean; Governance Agent owns ongoing source/SBOM/advisory review and future authorized patched candidates.
- Actual17.4code/lock and deployment are verified after PR18squash1243098. Five venues connected; individual stale intervals remain possible. Source clocks/fees/private eligibility/profitability remain unproven.
- A second older project collector was discovered sharing the DBand stopped after identity/handle checks. No exclusive runtime DBprocess lock was implemented; prevent duplicate starts operationally and validate pre-consolidation history lineage/replay. Do not erase records or assume old history is research-clean.
- Verified backup/cold-checkpoint work preserved1,269,185checkpointed records; max durableID1,447,800survived later consolidation. The earlier checkpoint is not described as exclusive because the other collector was found later. Finite5GiBquota/manual WAL recovery/backup lifecycle remain; no seven-day capacity or power-loss/indefiniteoperation guarantee.

These are maintenance/risk constraints, not authorization to start Phase2or change architecture/security/financial limits automatically.
