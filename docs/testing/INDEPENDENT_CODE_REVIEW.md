# Independent core and integration review

Review date: 2026-12-01 (owner timezone). Actual independent process: `/root/dashboard`, acting as Independent Code Review / QA. Authors: `/root` (core/API/governance), `/root/exchange_adapters` (venue adapters). This reviewer authored dashboard assets and browser/DOM checks; those authored files are explicitly outside this independent review scope. UI independent review is performed by `/root/architecture_docs`.

Status: independent source review complete, including the Coinbase issue #12 remediation over bootstrap commit `19cb5e5`; freshness and shared-connection sequence defects remediated and independently verified. No unresolved critical or high source-review finding observed in this reviewed scope. The accepted Phase 1 limitations below remain explicit; CI and actual GitHub approval/protection gates are separate. This is a native subagent review, not a GitHub human approval or impersonated repository review.

## Findings

| ID | Severity | Finding and required resolution |
| --- | --- | --- |
| P1-REV-01 | Medium, resolved | `OrderBook.view` accepted a negative wall-clock age as fresh. Reproduced with received=1000, now=999, stale threshold=5000 -> stale false. Author now fails closed on negative age in book and exchange state, validates sequence types and prevents lost sequences. Regression independently passed. |
| P1-REV-02 | Medium limitation | Retention removes the initial snapshot while retaining later deltas for a long-running stream. Raw retained-event retrieval is operational, but complete reconstruction across the retained interval needs periodic checkpoint/anchor handling. Document this limit and do not claim a validated full replay engine; add checkpoints before relying on reconstructable replay. |
| P1-REV-04 / issue #12 | Medium, resolved | Live Coinbase control envelopes consumed connection sequence slots and caused false market-only gaps. The adapter now validates every inbound connection envelope before filtering, while normalized BookEvent.previous_sequence remains the last accepted book event. Independent regressions confirm interleaved acknowledgements/heartbeats do not cause false gaps, duplicates do not advance state, and a genuinely missing envelope still raises AdapterError. Post-fix bounded soak evidence is summarized below. |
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
- Initial public browser run exposed Coinbase false reconnects. A subsequent author-run 45-second diagnostic reproduced eight false reconnects; failed evidence is preserved as `docs/testing/PUBLIC_SOAK_BEFORE_FIX.json`. This triggered issue #12 and the sequence correction reviewed below.
- Focused remediation review independently inspected `connection_sequence`, stream ordering, normalized predecessor handling and actual-gap regression. `python -m pytest -q` -> **70 passed**, one upstream Starlette/httpx deprecation warning; affected source/test Ruff checks passed. An earlier attempted command referenced nonexistent test_verification.py and collected no tests; it was corrected to actual files before these successful runs.
- Independently inspected author-produced post-fix `PUBLIC_SOAK_RESULTS.json`: 45.06 seconds, Coinbase 702 accepted messages / 0 errors / 0 reconnects; Binance.US 132 messages / 0 errors / 0 reconnects; both books valid and fresh. Bitrue remained restricted with its single expected rejection. This reviewer did not execute that second soak; the adapter author did. It is bounded verification, not a long-term reliability guarantee.
- Current Engine collector only applies generic disconnect invalidation when book.valid is true, preserving any original controlled domain invalidity reason. Inspected current condition and bootstrap comparison: no additional engine diff is required.
- Reviewed the bounded public soak script: market-only Settings, temporary SQLite, monotonic 45-second bound, safe public telemetry and finally-close cleanup; no private account/financial operations.

## Inspected source fingerprints

These SHA-256 hashes identify current reviewed text after canonical Git LF normalization (`CRLF` replaced with `LF`), matching `.gitattributes`; they are content fingerprints, not Git commit object IDs. The base commit is `19cb5e5`, followed by the issue #12 working-copy fix pending its final commit. Later source changes require focused rereview. Initial hosted CI run 46758020858 passed for the bootstrap revision, as reported by the Orchestrator; the issue #12 commit requires its own final hosted run.

| File | SHA-256 |
| --- | --- |
| `src/quantaris/domain.py` | `643302f8056faa5fb106e9d8e39c383cf0d5ca5d69586ecb7f8b366968e219c3` |
| `src/quantaris/config.py` | `d606bc2fc33ab779df72fc50814fd534bd169b8717d709e7c4e439462b174765` |
| `src/quantaris/engine.py` | `854553307a41e311c8dea3b6abb6ac64306eaf0ca56a8086e8ccc599c82128ff` |
| `src/quantaris/storage.py` | `457b901ab62855d3c9d6515010cc7adb460de4a822ae37f3b0b99b460165aef1` |
| `src/quantaris/api.py` | `c156f3083798207e899fd45e47e12f37d3d8fc5f0ac2174a3c259a4bc7c943c9` |
| `src/quantaris/schemas.py` | `de2cf177fa5cc2e3c0587a82e806fbabc905eea5d007159bf29585f084c11602` |
| `src/quantaris/adapters/base.py` | `9b5759e548627591a1ac5a314b08db929c69004b6e658f8d6afc975d1237e392` |
| `src/quantaris/adapters/coinbase.py` | `9c48a6b5b572b2a2fd927a2428e08c728cc0eb70b35e965f6c0becf97b111622` |
| `src/quantaris/adapters/binance_us.py` | `4b2cf2fa151c0d0b12cd236e58bf7c0968e68c1d1a67910ed7e7f9a7133e22d8` |
| `src/quantaris/adapters/bitrue.py` | `f296a1f233ef40c34ec6ca79ef812a969c0f937e48ab22819b129f27d8a12492` |
| `src/quantaris/adapters/http.py` | `b45773eeea8c787d73db4d1987c165c38abf38b620210691c949469f780a86ee` |
| `tests/test_domain.py` | `334d7b4109e032ece5efb18d0d89d47d13a5602e19df533eccfd1ad0e594987b` |
| `tests/test_runtime.py` | `be040f1bf76b582013c41f72e6b0aebecd4687c08d6969a2acb5fec7f0f4453e` |
| `tests/test_adapters.py` | `4c4d055eba33639c5bdb0e0f19d25d0731d1f7ed1fb35e6cb219cfe62e89f78b` |
| `.github/workflows/ci.yml` | `c2ffa37c06858efed4ac760de913f1a7fd2d33261aa0b9796a320f881f60a7b4` |
| `scripts/github_governance.py` | `80df7763e5d956b9c967a07f02805ab8b3867b543a7ee80a47459db47307f888` |
| `scripts/soak_public.py` | `2cbae23d7246e5f1afbf8c7617788d772fbc1a9e2fc79c4cb1b814d99aca3abb` |

## Remediation verification

P1-REV-01 is resolved: negative age fails stale; regression and focused suite independently passed. Reviewed current sequence type/lost-sequence boundaries. Root explicitly accepted and will document P1-REV-02 as retained-event retrieval only (checkpoint reconstruction deferred), and P1-REV-03 as synchronous local pipeline with limited benchmark scope; no full historical backtester or sustained performance claim is approved. A representative pipeline benchmark is being added by root and requires its own recorded result.

Source review approves the read-only Phase 1 foundation and issue #12 correction within these declared limits. No blocking code-review finding remains for the fingerprinted source. The removed market-only +1 assertion was replaced by stricter full-envelope continuity validation; genuine missing sequences still fail closed, so this is a protocol correction rather than weakening a quality gate. Final CI, remote protection feasibility and required real GitHub approving identity remain separate mandatory merge gates. This report cannot supply a GitHub identity or override branch policy. Later changes to fingerprinted files require focused review.
