# Work breakdown

| Task | Requirement | Lead / supporting roles | Dependencies | Deliverable |
| --- | --- | --- | --- | --- |
| WP-01 | P1-ORG/GOV | Orchestrator, Product, PM, Docs, Governance | Existing Git inspection | Portable roles/docs, issues/PR controls |
| WP-02 | P1-ARCH | Architecture, SRE, GPU | WP-01 | ADRs, environment, reproducible foundation |
| WP-03 | P1-SAFE | Security, Risk, Backend | WP-02 | Fail-closed config, threat model, scans |
| WP-04 | P1-ADAPTER | Architecture, Exchange, Quant | WP-02/03 | Public contract and exact event model |
| WP-05 | P1-EXCHANGE | Exchange, Risk | WP-04 | Two eligible public adapters plus restricted Bitrue evidence |
| WP-06 | P1-BOOK/DATA | Backend, Data | WP-04 | Validated books, collector recovery, history/retention |
| WP-07 | P1-OBS | Performance, SRE | WP-05/06 | Measured monitoring and benchmark |
| WP-08 | P1-UI | Frontend, Product | WP-06/07 | Local operational dashboard |
| WP-09 | P1-TEST/GOV | QA, Security, Governance | Applicable implementation | Meaningful deterministic CI and security gates |
| WP-10 | P1-ACCEPT | QA, independent Review, Docs, Orchestrator | WP-01..09 | Reviewed acceptance with exact blockers |

No task completes on code generation alone. BACKLOG.md records current ownership, affected files, acceptance, tests/review findings and evidence.
