# Security review record

Reviewed2026-12-01. Actual independent architecture_docs UI/governance/security report is docs/testing/GOVERNANCE_REVIEW.md;actual independent dashboard core/adapters report is INDEPENDENT_CODE_REVIEW.md. Both identify authorship exclusions and SHA256 fingerprints. Neither is a GitHub account approval. Independent core QA exchange_adapters reran70 passing tests;it does not approve its own adapters.

Verified controls: MARKET_DATA_ONLY exclusively;loopback settings/TrustedHost;read-only API;no private/order/transfer/withdrawal implementation;bounded finite exact decimals;atomic book failure invalidation;sequence/gap/duplicate freshness controls;source/receive timestamps distinct;fixed official TLS endpoints;bounded messages/response bodies/retries;no redirect following;Bitrue restriction before network;parameterized SQLite/bounded queries;CSP/textContent rendering;no implicit env-file load or exchange credential intake.

Actual remediation: GOV01 high unsafe auto-merge eligibility now verifies all mandatory check/review/admin/force/deletion/conversation controls,independently tested. GOV02–04 issue/label failures remain failures with diagnostics. Core P1-REV01 negative-age freshness corrected with regression. UI01 monotonic expiry and UI02 fixture labeling corrected. Build/CI blockers resolved under independent review. No failing assertion/gate was weakened to achieve success.

Scan status: Orchestrator reports whole Ruff/Bandit clean,final locked audit including setuptools84.2.1 no known advisories. Adapter process separately ran scoped Bandit exit0. Root reports final locked backend audit clean and staged404321 bytes/history367624 bytes scans clean;corrected-revision hosted CI pending. Source inspection/scanner success is bounded evidence,not proof of zero secrets/vulnerabilities. Governance reviewer assessed broader browser-smoke B310:target internally constructed loopback constant/allocated port,no attacker-selected scheme;exact report records disposition.

Actual remote APIs:private repo preserved,Dependabot alerts/security updates enabled,default Actions token read-only/workflow approval disabled,merged feature cleanup enabled. Protection403 requires plan change;hosted secret scanning/push protection422 unavailable;private reporting404. Auto-merge disabled. Native review cannot enforce absent remote rules or invent another approving account;keep PR unmerged until equivalent mandatory controls/review verified.

Residual risks:local service assumes trusted workstation;LAN/remote identity architecture not delivered. Retained events may lose snapshot baseline,no replay/reconciliation guarantee. SQLite/full-book work shares event loop;representative disk-stall/load tests needed before subscription scale. Public source timestamps depend on clock quality,not execution latency. Advisory data changes;scan final lock/revision. Future account/credential/tenant/execution security requires separate authorization and review.

Disposition: real reports substantiate remediated findings within scope; focused core/adapters reviewer approves issue12 corrected source with no blocking finding. Corrected-revision security/CI gates require final evidence. No trading/Phase2/production approval.

## Final local reconciliation — 2026-12-01

This entry supersedes earlier pending local-review/scan/browser/hardware entries above. Final remote revision checks remain pending.

Corrected Coinbase issue #12 checks every shared connection envelope before filtering market events; acknowledgements consume sequence slots. Original failed soak is preserved in PUBLIC_SOAK_BEFORE_FIX.json. The corrected integrated Engine soak ran 45.06 seconds: Coinbase 702 messages and Binance.US 132 messages, each with zero transport/protocol errors and zero reconnects. Both books were valid/fresh (ages 10 ms and 64 ms). Bitrue's restriction event is expected; no Bitrue network request occurred. This bounded test does not establish long-run reliability.

Independent reviewer /root/dashboard reviewed corrected source and reran 70 tests plus Ruff with no blocking finding. Independent core QA /root/exchange_adapters ran 70 tests in 3.01 seconds; core line coverage 97.50%, combined 98.33%. Root reports final locked dependency audit including setuptools 84.2.1 clean; initial staged Gitleaks 404321 bytes and two-commit history 367624 bytes clean. Final changed revision must run applicable gates again.

Root repeated actual public browser verification after the fix: both venue rows FRESH, public source, fixture warning hidden, no console errors. Pre-fix artifact is preserved as PUBLIC_APPLICATION_BEFORE_FIX.json; latest PUBLIC_APPLICATION_RESULTS.json records the corrected run. Fixture browser and independent monotonic freshness DOM checks also passed.

Authorized read-only discovery resolved initial sandbox hardware restrictions: ENVIRONMENT_INVENTORY.json and LOCAL_ENVIRONMENT.md record i5-8600K six cores, RAM 17035137024 bytes, Windows 10 Home, D: free 583227682816 bytes, GTX1060 6GB, Docker 28.1.1 and WSL2. Volume-to-physical-device mapping remains unverified; Rust is absent from PATH, CUDA toolkit is not established.

Initial feature commit 19cb5e5 is on draft PR [#11](https://github.com/gorbani913/quantaris/pull/11), with initial hosted run 46758020858 quality/security/browser success. Corrected source has not yet been attributed a final commit/run here. Governance must append actual final commit, applicable scans, push/PR checks and Git status after execution. Private-plan protection and approving-identity limits remain; auto-merge disabled, no main push/merge, no Phase2/trading/production authorization.
