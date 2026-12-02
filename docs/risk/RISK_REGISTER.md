# Risk register

| ID | Risk | Owner | Mitigation / disposition |
| --- | --- | --- | --- |
| R-01 | Unintended real financial action | Security/Risk | No private transport; mode rejection; negative tests; remains monitored |
| R-02 | Gapped/stale/crossed book presented as valid | Exchange/Data | Protocol validation, invalidation, resnapshot, freshness and boundary tests |
| R-03 | Venue regional/API restriction | Exchange/Risk | Dated official evidence; classify restricted/pending; no bypass |
| R-04 | False precision/profit/latency confidence | Quant/Performance | Decimal values, provenance, sample semantics and no profitability claims |
| R-05 | Dependency/CI compromise or secrets | Security/Governance | Pins, scanners, least privilege, no exchange secrets |
| R-06 | Disk growth/corrupt history | Data/SRE | Configurable retention, transactions, metrics and consistent backups |
| R-07 | GitHub plan prevents protections | Governance | Initial API 403; report exact limitation; no claim of enforcement; hold unsafe merge |
| R-08 | Single collaborator prevents GitHub independent approval | Governance/Review | Native independent report plus appropriate real human review before mandatory merge |
| R-09 | Agent context/ownership drift | Orchestrator/Docs | AGENTS load order, non-overlapping ownership, handoff and task evidence |
| R-10 | Unmeasured CPU/GPU/storage limits | Performance | CPU-only baseline, real benchmark, defer acceleration |
| R-11 | Future legal/commercial scope uncertainty | Risk/Product | No later phase; primary research and professional assessment before activation |

No risk is closed by policy text alone. Link actual finding/test/PR evidence when disposition changes.


## Continuation operating risks

| ID | Current observation | Required disposition before broader use |
| --- | --- | --- |
| R-12 | Full discovery3557markets but only15subscriptions; verified asset membership intentionally narrow | Expand identity evidence pervenue and choose additional subscriptions by measured liquidity/resource capacity, never ticker coincidence |
| R-13 | USD/USDT/USDC distinct; actual account fees unknown where public schedules do not resolve them | Future detector must price conversion, both fees, depth/slippage and inventory; unknown is not zero |
| R-14 | Host/source offsets about4seconds | Verify clock quality and synchronized executable-quote policy before any opportunity/execution decision |
| R-15 | Bitstamp recoveries and earlier thin-pair Binance staleness observed | Preserve counts; selection improvement does not establish uninterrupted feeds or day-long uptime |
| R-16 |5GiB physical SQLite budget can be reached before7day age ceiling; DELETE does not shrink allocation | Forecast workload growth; stop/verified archive/new-DB rotation or explicitly approved backend/capacity change before exhaustion |
| R-17 | Single Python process retains GIL/host/disk contention despite worker isolation | Monitor representative full-depth ingress/API/durability tails; use ADR0004 thresholds before scaling |
| R-18 | Small retail capital and public fee tiers can erase apparent spreads | No profit claim or capital commitment in Phase1; future quantitative validation needs explicit Phase2 authorization |

No public-data integration certifies a particular private account's eligibility or permission to trade. Owner controlled-merge policy approval remains pending; local controls do not repair unavailable GitHub server enforcement.
