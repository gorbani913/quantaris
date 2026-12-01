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
