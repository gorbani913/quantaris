# Requirements traceability

| Requirement | Work package | Implementation/docs | Verification and evidence owner |
| --- | --- | --- | --- |
| P1-ORG | WP-01 | AGENTS.md, CLAUDE.md, agents/, registry/handoffs | Documentation context audit; Orchestrator |
| P1-ARCH | WP-02 | Architecture ADRs; src/quantaris boundaries; environment inventory | Build/start/shutdown and architecture review; QA |
| P1-SAFE | WP-03 | config.py, api.py, no private transports; security/risk docs | Runtime/config/security negatives; Security + Review |
| P1-ADAPTER | WP-04 | adapters/base.py, adapter tests | Mock protocol/contract tests; Exchange + QA |
| P1-EXCHANGE | WP-05 | adapters/coinbase.py, binance_us.py, restricted bitrue.py; docs/exchanges | Official evidence, optional public probe; Exchange + Review |
| P1-BOOK | WP-06 | domain.py, engine.py | Domain/sequence/property/stale/recovery tests; QA |
| P1-DATA | WP-06 | storage.py | Reopen/retention/replay tests; Data + QA |
| P1-OBS | WP-07 | engine.py, api.py, benchmark/probe scripts | Metrics/latency/resource evidence; Performance |
| P1-UI | WP-08 | static/index.html, app.css, app.js | API/asset/browser smoke; Frontend + QA |
| P1-TEST | WP-09 | tests/, lock/manifests and CI | Actual test/scanner/coverage reports; QA + Security |
| P1-GOV | WP-01/09 | .github/, governance docs | Issue/branch/commit/PR/run/review links; Governance |
| P1-ACCEPT | WP-10 | PHASE1_ACCEPTANCE.md | 30-condition evidence and independent findings; Orchestrator |

GitHub issue/PR numbers must be recorded from actual remote responses in BACKLOG.md/GITHUB_WORKFLOW_STATUS.md rather than invented. Current completion evidence resides in TEST_RESULTS.md and review reports. Proposed design is not implementation evidence.
