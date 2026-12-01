# Product requirements

Status: approved Phase 1 requirements distilled from source directives. Evidence is recorded separately; requirements are not completion claims.

| ID | Required outcome | Acceptance reference |
| --- | --- | --- |
| P1-ORG | 18 provider-neutral roles, task ownership, independent review and portable handoff | AC-01 |
| P1-ARCH | Justified modular architecture, environment inventory and reproducible local startup | AC-02 |
| P1-SAFE | MARKET_DATA_ONLY enforced; no credentials, private actions or order path | AC-03 |
| P1-ADAPTER | Public venue-neutral discovery/metadata/event contract and capability/error semantics | AC-04 |
| P1-EXCHANGE | Coinbase, Binance.US and Bitrue public integration status with current official evidence; no bypass | AC-05 |
| P1-BOOK | Exact pair/price/quantity, atomic books, sequences, duplicates, gaps, stale/recovery | AC-06 |
| P1-DATA | Transactional history, configurable retention, restart/replay foundations and lineage | AC-07 |
| P1-OBS | Health, error/reconnect/throughput and measured latency percentiles/resources | AC-08 |
| P1-UI | Professional accessible local dashboard rendering real public or explicitly labeled fixture data | AC-09 |
| P1-TEST | Deterministic unit/contract/integration/API/UI/security/failure tests; core coverage >=85% | AC-10 |
| P1-GOV | Linked issues/feature branches/PRs, meaningful pinned CI/scanners and controlled reviews/merge | AC-11 |
| P1-ACCEPT | Independent review, actual QA/security/performance/connectivity evidence and honest acceptance | AC-12 |

Priorities are P0 safety/integrity/governance, P1 public monitoring/observability, P2 usability and future specifications. Public connectivity may be blocked by eligibility or network: record exact evidence and continue safe independent work.

Excluded: arbitrage detection/ranking, paper trading, authenticated integrations, real orders, transfers, leverage, customer billing, production release and Phase 2. Their requirements remain proposed future design.
