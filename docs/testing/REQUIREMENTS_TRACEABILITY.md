# Requirements traceability

Local QA snapshot2026-12-01:70 deterministic tests pass. Actual source fingerprints/findings in independent reports. Requirement IDs join Master WP and GitHub grouping; numbers intentionally differ. Branch feature/phase1-foundation; commit/PR/hosted results pending actual execution.

| Requirement | Master WP / actual GitHub issue | Implementation | Verification / remaining gate |
| --- | --- | --- | --- |
| P1-ORG | WP01 / [#1](https://github.com/gorbani913/quantaris/issues/1) | AGENTS/CLAUDE/context/18 roles/registry/handoffs | Independent repository context audit; final committed handoff pending |
| P1-GOV | WP01,09 / [#2](https://github.com/gorbani913/quantaris/issues/2) | CI/CODEOWNERS/forms/templates/Dependabot/governance | test_governance controls/traceability + independent mocked failure checks; actual API evidence; protection/identity block,hosted CI pending |
| P1-ARCH | WP02 / [#3](https://github.com/gorbani913/quantaris/issues/3) | ADR0001–0003,modular code,lock/wheel | Local install/build/start; clean hosted build pending,hardware gaps explicit |
| P1-SAFE | WP03 / [#3](https://github.com/gorbani913/quantaris/issues/3) | config,read-only API,no private transports | test_config_fail_closed,environment_mode_cannot_enable_orders,read_only_api_contract_and_dashboard; independent inspection; final scans pending |
| P1-ADAPTER | WP04 / [#4](https://github.com/gorbani913/quantaris/issues/4) | base and venue contracts |22 protocol tests: precision/path/rate limits/snapshot/overlap/duplicates/gaps/retries; independent report |
| P1-EXCHANGE | WP05 / [#5](https://github.com/gorbani913/quantaris/issues/5) | Coinbase/Binance.US public,Bitrue restricted,7 venue specs | Official dated sources + actual core-validated probes; Bitrue blocked before network;4 additional adapters proposed only |
| P1-BOOK | WP06 / [#6](https://github.com/gorbani913/quantaris/issues/6) | domain,engine | precision_property,snapshot_delta_duplicate_and_delete,invalid_snapshot,sequence_gap_recovery,out_of_order,clock_rollback,invalid_sequence_types,sequence_cannot_disappear; live depth |
| P1-DATA | WP06 / [#6](https://github.com/gorbani913/quantaris/issues/6) | SQLite schema_version1,retention/query | persistence_restart_retention_and_bounds; raw retrieval only,baseline snapshot may be pruned;reconstructable replay deferred |
| P1-OBS | WP07 / [#7](https://github.com/gorbani913/quantaris/issues/7) | processing percentiles,resources/metrics,probe/benchmark | API tests + actual samples; sustained load/storage stall/SLO deferred |
| P1-UI | WP08 / [#8](https://github.com/gorbani913/quantaris/issues/8) | static read-only mode/source/markets/books/status | Node DOM + Edge fixture smoke + independent UI review;owning reviewer confirms final UI revision |
| P1-TEST | WP09 / [#9](https://github.com/gorbani913/quantaris/issues/9) | tests,meaningful CI/scanners/review reports |70 pass;core line97.50%/combined98.33%;final scans/hosted CI/review disposition pending |
| P1-ACCEPT | WP10 / [#10](https://github.com/gorbani913/quantaris/issues/10) | all30 PHASE1_ACCEPTANCE conditions assessed | Independent core QA executed;final closure pending,merge held absent equivalent mandatory controls |

Author tests are not independent approval. Financial strategy/order/risk tests become mandatory as corresponding separately authorized functionality exists; no later-phase implementation/authorization is claimed.

## Final local reconciliation — 2026-12-01

This entry supersedes earlier pending local-review/scan/browser/hardware entries above. Final remote revision checks remain pending.

Corrected Coinbase issue #12 checks every shared connection envelope before filtering market events; acknowledgements consume sequence slots. Original failed soak is preserved in PUBLIC_SOAK_BEFORE_FIX.json. The corrected integrated Engine soak ran 45.06 seconds: Coinbase 702 messages and Binance.US 132 messages, each with zero transport/protocol errors and zero reconnects. Both books were valid/fresh (ages 10 ms and 64 ms). Bitrue's restriction event is expected; no Bitrue network request occurred. This bounded test does not establish long-run reliability.

Independent reviewer /root/dashboard reviewed corrected source and reran 70 tests plus Ruff with no blocking finding. Independent core QA /root/exchange_adapters ran 70 tests in 3.01 seconds; core line coverage 97.50%, combined 98.33%. Root reports final locked dependency audit including setuptools 84.2.1 clean; initial staged Gitleaks 404321 bytes and two-commit history 367624 bytes clean. Final changed revision must run applicable gates again.

Root repeated actual public browser verification after the fix: both venue rows FRESH, public source, fixture warning hidden, no console errors. Pre-fix artifact is preserved as PUBLIC_APPLICATION_BEFORE_FIX.json; latest PUBLIC_APPLICATION_RESULTS.json records the corrected run. Fixture browser and independent monotonic freshness DOM checks also passed.

Authorized read-only discovery resolved initial sandbox hardware restrictions: ENVIRONMENT_INVENTORY.json and LOCAL_ENVIRONMENT.md record i5-8600K six cores, RAM 17035137024 bytes, Windows 10 Home, D: free 583227682816 bytes, GTX1060 6GB, Docker 28.1.1 and WSL2. Volume-to-physical-device mapping remains unverified; Rust is absent from PATH, CUDA toolkit is not established.

Initial feature commit 19cb5e5 is on draft PR [#11](https://github.com/gorbani913/quantaris/pull/11), with initial hosted run 46758020858 quality/security/browser success. Corrected source has not yet been attributed a final commit/run here. Governance must append actual final commit, applicable scans, push/PR checks and Git status after execution. Private-plan protection and approving-identity limits remain; auto-merge disabled, no main push/merge, no Phase2/trading/production authorization.
