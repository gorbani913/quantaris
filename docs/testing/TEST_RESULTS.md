# Executed verification results

Date2026-12-01 America/Los_Angeles. Working-copy evidence on base314e8ba, feature/phase1-foundation. Governance must append actual tested commit/PR/CI URLs; local success does not imply hosted success.

Independent core QA process /root/exchange_adapters ran:

```powershell
.venv/Scripts/python.exe -m pytest --cov=quantaris.domain --cov-report=term-missing -q
```

Actual outcome: **70 passed,1 warning in3.01s**, exit0. Domain80 statements,2 misses (defensive InvalidOperation lines13–14),40 branches,0 partial branches. Line/statement97.50%, combined statement/branch98.33%; configured85% target passed. Warning: Starlette TestClient current httpx integration deprecation. No assertion/test was suppressed. Auditor authored adapters/tests, not core; independent adapter approval belongs to /root/dashboard.

| Check | Actual result/evidence | Limit |
| --- | --- | --- |
| Adapter contracts |22 tests passed, latest1.33s; scoped Ruff/Bandit/compile passed | Synthetic/mock inputs; no deterministic CI exchange network |
| Whole suite |70 passed above | Exact-value property, gaps/duplicates/ordering, stale/rollback, raw-event retention/reopen, async recovery, API/config/security, governance, Node DOM |
| Whole lint/security | Orchestrator reports Ruff/Bandit clean; independent governance reviewer ran affected checks | Final complete gate evidence owned by Orchestrator |
| Dependency audit | Final locked audit including setuptools84.2.1 reports no known vulnerabilities | Advisory snapshot; final lock must be scanned |
| Secret scan | Checksum-pinned Gitleaks workflow configured | Root executed staged404321 bytes and2-commit/history367624 bytes scans with no leaks;bounded evidence,not proof of zero secrets |
| Wheel | Local and clean Ubuntu hosted wheel builds passed, artifacts uploaded | No production release |
| Browser | BROWSER_RESULTS.json: passed Edge158.0.4370.33, isolated service health200, fixture/exact values/search/selection,390px viewport,outage/recovery,no unexpected errors | Clearly synthetic fixture; final edited UI browser revision confirmed by owning reviewer |
| Public connectivity | CONNECTIVITY_RESULTS.json: Coinbase903/Binance.US629 markets, snapshots+deltas through core validator | Short session; Bitrue restricted before network |
| Microbenchmark | BENCHMARK_RESULTS.json:10000 one-level deltas,p50=4.5µs,p95=5.1µs,p99=6.6µs,max53.0µs | Excludes IO/network/full-depth cost; no execution-latency/SLO claim |
| Full-depth application | Coinbase snapshot12697 bids/25705 asks,3 apply samples4.23–130.36ms; Binance402/1239,3 samples0.151–5.804ms | Includes initial snapshot, insufficient sample for percentile claims |
| Hosted CI | Corrected source e21b5dd passed quality/security/browser in PR46759080600 and push46759073735 | Current exact documentation head also needs its PR checks; no merge bypass |

Independent reports: INDEPENDENT_CODE_REVIEW (actual /root/dashboard core/adapters reviewer), GOVERNANCE_REVIEW (actual /root/architecture_docs UI/governance reviewer, excluding own docs). Source digests identify reviewed snapshot; changes require focused rereview.

Verified remediation: real Coinbase snapshot exceeded initial10000-per-side bound; root corrected bounded capacity100000 and live full-depth reconstruction passed. Negative wall-clock-age freshness now fails closed. Boolean/noninteger/negative/disappearing sequence regression tests pass. Independent governance mocks verified complete controls before auto-merge and truthful failed issue/label synchronization. UI fake-clock test verifies stale labels during hung request.

Persistence tests establish durable retained raw events and bounded queries. Retention may remove baseline snapshots; tests do not prove reconstructable historical/restart books, checkpointed replay or backtesting. Later-phase fees/profitability/exposure/orders/risk/reconciliation tests are deferred with their absent unauthorized capabilities.

## Final local reconciliation — 2026-12-01

This entry supersedes earlier pending local-review/scan/browser/hardware entries above. Corrected source revision e21b5dd9d11674840b3d597f17d5e9545e4390e5 passed all quality/security/browser jobs in actual PR CI46759080600 and push CI46759073735. See GITHUB_WORKFLOW_STATUS for links and readback evidence.

Corrected Coinbase issue #12 checks every shared connection envelope before filtering market events; acknowledgements consume sequence slots. Original failed soak is preserved in PUBLIC_SOAK_BEFORE_FIX.json. The corrected integrated Engine soak ran 45.06 seconds: Coinbase 702 messages and Binance.US 132 messages, each with zero transport/protocol errors and zero reconnects. Both books were valid/fresh (ages 10 ms and 64 ms). Bitrue's restriction event is expected; no Bitrue network request occurred. This bounded test does not establish long-run reliability.

Independent reviewer /root/dashboard reviewed corrected source and reran 70 tests plus Ruff with no blocking finding. Independent core QA /root/exchange_adapters ran 70 tests in 3.01 seconds; core line coverage 97.50%, combined 98.33%. Root reports final locked dependency audit including setuptools 84.2.1 clean; initial staged Gitleaks 404321 bytes and two-commit history 367624 bytes clean. Final changed revision must run applicable gates again.

Root repeated actual public browser verification after the fix: both venue rows FRESH, public source, fixture warning hidden, no console errors. Pre-fix artifact is preserved as PUBLIC_APPLICATION_BEFORE_FIX.json; latest PUBLIC_APPLICATION_RESULTS.json records the corrected run. Fixture browser and independent monotonic freshness DOM checks also passed.

Authorized read-only discovery resolved initial sandbox hardware restrictions: ENVIRONMENT_INVENTORY.json and LOCAL_ENVIRONMENT.md record i5-8600K six cores, RAM 17035137024 bytes, Windows 10 Home, D: free 583227682816 bytes, GTX1060 6GB, Docker 28.1.1 and WSL2. Volume-to-physical-device mapping remains unverified; Rust is absent from PATH, CUDA toolkit is not established.

Reviewed corrected source e21b5dd is pushed to [PR #11](https://github.com/gorbani913/quantaris/pull/11). [PR CI46759080600](https://github.com/gorbani913/quantaris/actions/runs/46759080600) and [push CI46759073735](https://github.com/gorbani913/quantaris/actions/runs/46759073735) both passed all three jobs, including clean install/build,70 tests/coverage, full-history secrets/advisory/static scans and real Chromium smoke. Final local staged Gitleaks scanned135148 bytes; full history scanned3 commits/452890 bytes, no leaks. Exact locked dependency audit including setuptools84.2.1 found no known vulnerabilities. Private-plan protection and approving-identity limits remain; auto-merge disabled, no main push/merge, no Phase2/trading/production authorization. Documentation-only evidence commits can follow; read exact Git/PR head and checks.
