# Independent core and integration review

Review date: 2026-12-01 (owner timezone). Actual independent process: `/root/dashboard`, acting as Independent Code Review / QA. Authors: `/root` (core/API/governance), `/root/exchange_adapters` (venue adapters). This reviewer authored dashboard assets and browser/DOM checks; those authored files are explicitly outside this independent review scope. UI independent review is performed by `/root/architecture_docs`.

Status: independent source review complete; freshness defect remediated and independently verified. No unresolved critical or high source-review finding observed in this reviewed scope. The accepted Phase 1 limitations below remain explicit; CI and actual GitHub approval/protection gates are separate. This is a native subagent review, not a GitHub human approval or impersonated repository review.

## Findings

| ID | Severity | Finding and required resolution |
| --- | --- | --- |
| P1-REV-01 | Medium, resolved | `OrderBook.view` accepted a negative wall-clock age as fresh. Reproduced with received=1000, now=999, stale threshold=5000 -> stale false. Author now fails closed on negative age in book and exchange state, validates sequence types and prevents lost sequences. Regression independently passed. |
| P1-REV-02 | Medium limitation | Retention removes the initial snapshot while retaining later deltas for a long-running stream. Raw retained-event retrieval is operational, but complete reconstruction across the retained interval needs periodic checkpoint/anchor handling. Document this limit and do not claim a validated full replay engine; add checkpoints before relying on reconstructable replay. |
| P1-REV-03 | Low limitation | SQLite commit/prune and full book sorting/copying occur on the event loop. The single-level benchmark excludes persistence/network and cannot substantiate full ingestion responsiveness under disk stalls or large books. Document benchmark limits and measure representative end-to-end load before increasing subscriptions. |

The hardcoded market choice initially supported only BTC-USD; root remediated it to prefer BTC-USD then BTC-USDT during review. Current status and markets endpoints now have explicit response models after concurrent author updates. Bitrue is fail-closed with no network access for this US deployment.

## Review observations

- No authenticated exchange transport, order submission, transfer, withdrawal or trading-enable path found in inspected runtime/adapters.
- Settings permit only MARKET_DATA_ONLY and loopback binding. API defines read-only methods, TrustedHost checks and restrictive response headers.
- Decimal inputs are bounded and finite; book application validates copied sides before commit; invalid/gapped books fail closed; duplicates do not refresh timestamps. Persistence failure invalidates the affected book.
- Coinbase sequences and Binance snapshot/overlapping-range handling have deterministic protocol tests. Actual exchange connectivity and jurisdiction research must be assessed separately from fixture tests.
- Governance workflow has SHA-pinned Actions and least-privilege permissions. It does not embed private exchange credentials. GitHub plan/permission enforcement is separate evidence, and this review does not authorize bypassing required reviews/protections.
- API status uses typed schemas with exact price/quantity strings. Existing deterministic coverage and CI outcomes must still pass at the final revision.

## Executed verification by this reviewer

- Node syntax check: passed.
- Dashboard deterministic DOM test: passed, including exact long decimal strings, hostile symbol/alert text, fixture labeling, filtering, hung-request monotonic freshness expiry, disconnect and recovery.
- Headless installed Edge 158: passed isolated fixture service startup, mode/fixture/book rendering, filtering/selection, 390px viewport overflow check, HTTP 503 stale handling and recovery, zero unexpected console/page errors. Evidence: `docs/testing/BROWSER_RESULTS.json`. Screenshot inspected: `artifacts/dashboard.png`.
- Focused independent domain/runtime/adapter/dashboard suite: `python -m pytest tests/test_domain.py tests/test_runtime.py tests/test_adapters.py tests/test_dashboard.py -q` -> 66 passed, one upstream Starlette/httpx deprecation warning.
- Ruff for authored browser/DOM/public verification Python files: passed. Whole-suite, security scans and benchmark evidence are owned by root and must not be inferred from focused checks.
- Independent full PUBLIC application/browser verification: passed outside network-restricted sandbox. Actual Coinbase and Binance.US fresh normalized books were ingested and persisted; Bitrue remained restricted. Browser rendered actual public prices, public-source label and no fixture banner with no unexpected console/page errors. Evidence: `docs/testing/PUBLIC_APPLICATION_RESULTS.json`. Initial restricted-sandbox attempt had ConnectError; outside-sandbox rerun succeeded.
- Bounded public run observed Coinbase recovery (one error/reconnect before sampled valid snapshot, and a subsequent INVALID badge accurately rendered while Binance stayed fresh). This does not establish sustained feed stability. No prolonged soak test was performed; investigate recurring validation reasons before increasing subscription load.

## Inspected source fingerprints

These hashes identify the working-copy source reviewed. Later changes require focused rereview.

| File | SHA-256 |
| --- | --- |
| `src/quantaris/domain.py` | `643302f8056faa5fb106e9d8e39c383cf0d5ca5d69586ecb7f8b366968e219c3` |
| `src/quantaris/config.py` | `d606bc2fc33ab779df72fc50814fd534bd169b8717d709e7c4e439462b174765` |
| `src/quantaris/engine.py` | `b1dbf968e3187886e625afd6e66a7c2f659a712f8bf3104bcd88c9b2d27820d3` |
| `src/quantaris/storage.py` | `457b901ab62855d3c9d6515010cc7adb460de4a822ae37f3b0b99b460165aef1` |
| `src/quantaris/api.py` | `c156f3083798207e899fd45e47e12f37d3d8fc5f0ac2174a3c259a4bc7c943c9` |
| `src/quantaris/schemas.py` | `de2cf177fa5cc2e3c0587a82e806fbabc905eea5d007159bf29585f084c11602` |
| `src/quantaris/adapters/base.py` | `9b5759e548627591a1ac5a314b08db929c69004b6e658f8d6afc975d1237e392` |
| `src/quantaris/adapters/coinbase.py` | `c228e25ac80a90a50d350f3c31c6474e3a6edc336de720de45e7fae66a35c675` |
| `src/quantaris/adapters/binance_us.py` | `4b2cf2fa151c0d0b12cd236e58bf7c0968e68c1d1a67910ed7e7f9a7133e22d8` |
| `src/quantaris/adapters/bitrue.py` | `f296a1f233ef40c34ec6ca79ef812a969c0f937e48ab22819b129f27d8a12492` |
| `src/quantaris/adapters/http.py` | `b45773eeea8c787d73db4d1987c165c38abf38b620210691c949469f780a86ee` |
| `tests/test_domain.py` | `334d7b4109e032ece5efb18d0d89d47d13a5602e19df533eccfd1ad0e594987b` |
| `tests/test_runtime.py` | `be040f1bf76b582013c41f72e6b0aebecd4687c08d6969a2acb5fec7f0f4453e` |
| `tests/test_adapters.py` | `4d7d46e756199d5cf0e9846fc1fdccaf474a002026e5e3aa5a603f2ecc70184f` |
| `.github/workflows/ci.yml` | `c2ffa37c06858efed4ac760de913f1a7fd2d33261aa0b9796a320f881f60a7b4` |
| `scripts/github_governance.py` | `80df7763e5d956b9c967a07f02805ab8b3867b543a7ee80a47459db47307f888` |

## Remediation verification

P1-REV-01 is resolved: negative age fails stale; regression and focused suite independently passed. Reviewed current sequence type/lost-sequence boundaries. Root explicitly accepted and will document P1-REV-02 as retained-event retrieval only (checkpoint reconstruction deferred), and P1-REV-03 as synchronous local pipeline with limited benchmark scope; no full historical backtester or sustained performance claim is approved. A representative pipeline benchmark is being added by root and requires its own recorded result.

Source review approves the read-only Phase 1 foundation within these declared limits. Final CI, remote protection feasibility and required real GitHub approving identity remain separate mandatory merge gates. This report cannot supply a GitHub identity or override branch policy. Later changes to fingerprinted files require focused review.
