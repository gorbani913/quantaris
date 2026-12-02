# Independent complete-scope continuation review

Reviewer: actual native process `/root/final_review`. Date: 2026-12-01. Branch: `feature/13-phase1-continuation`, initially over `3a1136a3f81086a65d627a0ca156df3a003b3ef8`. Authors of the inspected implementation include `/root`, `/root/exchange_adapters`, `/root/dashboard` and `/root/architecture_docs`. This reviewer authored none of the implementation, tests, scripts or policies and owns only this report and the subsequently requested review attestation.

Status: **all four findings resolved and independently rechecked; no blocking source finding remains in the reviewed snapshot. Recommend acceptance of the reviewed Phase1 source subject to final committed provenance and required latest-head CI/security evidence.** This is a native independent review, not a formal GitHub account approval, owner approval, production release, merge eligibility decision or later-phase authorization.

## Inspected scope and method

Independently read the complete application, adapter and static source under `src/`; every test and fixture under `tests/`; every engineering/verification script under `scripts/`; `.github/` workflow, dependency configuration, ownership and issue/PR templates; `.githooks/pre-push`; `pyproject.toml`, `requirements.lock`, `.env.example`, `.gitignore`, `.gitattributes` and `.editorconfig`; and the source/policy scope selected by `scripts.merge_gate.source_paths()`. Read the four continuation scoped review reports as history and independently inspected their corrected source; their authors' approvals do not substitute for this review.

Reconstructed requirements from AGENTS, PROJECT_CONTEXT, PROJECT_STATUS, HANDOFF, ROADMAP, the consolidated continuation and exchange-expansion directives, product requirements, architecture/security documents and ADRs, engineering governance/quality/merge documents, the agent registry/independent-review role, backlog/open issues and recorded GitHub state. Actual working-tree status, branch and recent commits were inspected. Live remote status and public connectivity are the Orchestrator's separate verification responsibilities; this reviewer did not execute a public exchange probe or GitHub approval/merge.

## Findings

| ID | Severity / disposition | Inspected source, reproduction and consequence | Required resolution |
| --- | --- | --- | --- |
| FINAL-01 | Medium, blocking evidence correctness; resolved | The original probe helper intersected ticker-string sets and counted unknown same-ticker assets. | `verified_overlap_counts()` now uses canonical `build_catalog()` identities; `raw_symbol_overlap_count` separately labels raw text. The UNKNOWN regression and source inspection verify quarantine. Historical raw-count artifacts are explicitly identified in ASSET_IDENTITY_EVIDENCE.md rather than rewritten as canonical evidence. |
| FINAL-02 | Medium, blocking public contract; resolved | Original Binance.US trade emitted price `NaN`, quantity `-1`; original Kraken ticker returned bid `NaN`, ask `-1`, volume `Infinity`. Trade/ticker interfaces bypassed finite exact validation. | Shared `TradeEvent`/`Ticker` construction now uses domain exact validation, requires positive trade values/available prices, permits valid zero volume/None fields and validates int64 timestamps. Original reproductions now raise AdapterError; all-five malformed trade/ticker regressions passed in the independent complete suite. |
| FINAL-03 | Medium, blocking replay cursor; resolved | Original append/prune-all/append reused ID1 and returned no new records after cursor1. | Additive schema3 creates a persistent event counter seeded from existing maximum IDs. Allocation takes a write transaction before reading/incrementing that counter; pruning preserves it and restart never lowers it. Original reproduction now returns ID2; file-backed prune-all/reopen regression passed. No events table or payload was destructively replaced. |
| FINAL-04 | Medium, blocking review provenance; resolved | Original gate accepted a common-path manifest after a reviewed source control was deleted. | Gate now requires both reviewed and current source/config/policy path sets to equal the complete manifest. Original reproduction now refuses; source, requirements-lock and policy deletion regressions passed. |

## Independently executed verification

- `.venv/Scripts/python.exe -m pytest -q`: **175 passed**, one upstream Starlette/TestClient HTTPX deprecation warning, 9.40 seconds. This predates FINAL-02 remediation and proves the previous tests missed the invalid standalone trade/ticker values.
- `.venv/Scripts/python.exe -m pytest tests/test_domain.py --cov=quantaris.domain --cov-report=term-missing -q`: **38 passed** in 1.01 seconds; combined statement/branch coverage **98.47%**, 87 statements, two uncovered exception-path statements, 44 branches. This exceeds the existing 85% gate without weakening it.
- `node --check src/quantaris/static/app.js`: passed.
- `.venv/Scripts/python.exe scripts/browser_smoke.py --output evidence/local/final-review-browser.json`: **passed** in actual installed Edge 158.0.4370.33. Observed owned fixture health, MARKET_DATA_ONLY/source labels, exact bid strings, catalog/active/overlap distinction, safe source links, search/selection, explicitly synthetic 123-market pagination bounded to 50 DOM rows, 390px layout, HTTP503 stale invalidation/recovery, malformed HTTP200 null stale invalidation/recovery and no unexpected console/page errors. The owned fixture service/browser stopped. Ignored local JSON is supporting execution output; this report preserves the result in Git. This is synthetic browser evidence, not another five-venue public soak.
- Isolated in-memory patched WebSocket and HTTP MockTransport checks reproduced FINAL-02 without exchange network, credentials, orders or financial actions. No gigabyte allocation or destructive database operation was performed.
- Isolated in-memory SQLite append/prune/append reproduced FINAL-03: prior cursor1, new event ID1, and zero records returned after prior cursor1. This used a disposable synthetic database only.
- Isolated existing FixtureGit/review-fixture check reproduced FINAL-04: a source file present only in the claimed reviewed commit was omitted from current manifest and `verify_review()` still returned the accepted reviewer. No remote GitHub state or real approval was changed.
- After remediation, `.venv/Scripts/python.exe -m pytest -q`: **331 passed**, the same one upstream deprecation warning, **31.18 seconds**. This includes new trade/ticker, explicit venue-identity, retention cursor and deleted-review-path regressions. The former Gemini ADA fixture was replaced with a venue whose membership has evidence; the quarantine requirement was preserved.
- Independently repeated the original Binance trade, Kraken ticker, prune-all cursor and deleted-review-source reproductions against corrected source: both invalid financial contracts refuse, new history receives ID2 after expired ID1, and deleted source invalidates review.
- `.venv/Scripts/python.exe -m pip check`: no broken requirements. `.venv/Scripts/python.exe -m mypy`: no issues in all **10 configured source files**. The reviewed lock now includes pinned mypy and transitive dependencies.
- `.venv/Scripts/python.exe -m ruff format --check .`: **174 files already formatted**; Ruff check passed. Bandit on application and four governance entrypoints: **zero medium/high findings**,22 low findings, no skipped files or suppressions. This is the executed severity threshold, not a claim of zero low findings.
- `.venv/Scripts/python.exe scripts/benchmark_pipeline.py --seconds 0.5 --output evidence/local/final-review-pipeline.json`: all four synthetic offered targets passed consistency, drained history, rejection and API-error assertions. Achieved durable rates were approximately **82,832,1489,1541 events/s** at offered **100,1000,5000,10000**. Maximum observed API response times were approximately62,44,92,233ms. Ten20-level synthetic books,0.5 seconds offered workload per target and this workstation/disk only; these are a short regression gate, not sustained production throughput or exchange latency.
- Final affected review of explicit SHA256 metadata: **55 governance-control tests passed in3.01seconds**, and strict mypy again passed10 configured files. The added case accepts exact `{sha256:digest}` records, rejects changed digest content and rejects extra metadata keys. Legacy digest strings remain subject to the same64-character regex, complete reviewed/current path sets and both committed-blob comparisons. Reliability JSON now labels the same public source digests with their algorithm; its before/after source-change comparison is preserved. No scanner rule, allowlist or severity gate was changed. Scanner false-positive investigation/execution itself was performed by the Orchestrator, not falsely claimed as this reviewer's scan.

Final affected policy review permits recording only an actual explicit owner decision, with source/time, through authenticated gh if the owner explicitly instructs it; it does not permit an agent to originate, infer or manufacture approval. The actual GitHub owner-account/comment/digest checks remain mandatory, and no owner approval exists. Final `.env.example` capacity/discovery/selection settings match the validated configuration; no setting enables trading. Pipeline regression invocation is present in both local full-quality and hosted quality jobs. Staged source blobs were independently compared with canonical working-copy bytes before refreshing the manifest.

## Correctness and control observations

### Affected discovery-duration label review

Final visual QA identified that the exchange card's `rest_latency_ms` measures the complete `adapter.discover()` duration in the runtime, including paced multi-request metadata discovery. It is not a single-request network round trip. Independently inspected the one-line dashboard change from `REST round trip` to `REST discovery`, checked that the runtime surrounds the complete discovery call, and confirmed the other72source/config/policy hashes are unchanged. WS-connect and internal-book-processing measurements retain their distinct scopes. Independent Node syntax check and the existing dashboard DOM behavior test passed (one test). No runtime, protocol or financial behavior changed; no duplicate public measurement or complete335-test execution is claimed for this label correction. The earlier4c0f4ee attestation remains historical until a new committed report/source checkpoint is bound.

### Affected monitoring selection review

The preserved final300-second public measurement observed Binance.US with four reconnects and approximately89.53%fresh-venue samples while the other four eligible venues had100%fresh-venue samples; the measurement reports source unchanged,3557discovered markets,15active subscriptions and88canonical overlaps. These are inspected Orchestrator-produced observations, not an independently repeated public run. The pre-change result remains evidence and is not erased by the monitoring improvement.

The affected catalog/runtime change ranks monitor relevance using a labeled public-volume reference from the same verified canonical base **and quote** only. It retains each venue's actual unknown volume asNone and does not substitute proxy volume into the minimum local-volume filter. Unknown assets cannot supply cross-venue reference evidence. This is Phase1 monitoring relevance; no order, strategy, profitability or executable-liquidity ranking was added. Decimal `copy_negate()` keeps descending ordering exact beyond the default28-digit arithmetic context.

Only selected markets obtain opportunistic ticker metadata. Each subscription owns and cancels its optional metadata task; book streaming starts independently. Per-venue locking,15-second timeout,0.5-second minimum pacing and bounded Retry-After cooldown prevent unbounded metadata requests. Optional failure increments typed API `metadata_errors` and cannot prevent book startup. Market revision increments preserve catalog generation checks; unavailable ticker fields preserve previously established metadata.

Independent affected execution: catalog/runtime/history **43 tests passed in8.54seconds** with the same upstream TestClient warning; strict mypy passed all10configured files. Independent controlled probes verified that an indefinitely blocked ticker does not delay a valid accepted book, cancellation stops its metadata task, unknown venue volume cannot meet a positive local-volume threshold through a proxy, UNKNOWN tickers receive no reference, and24integer+18fraction volumes differing only in their final decimal digit retain correct ranking. Initial scoped Ruff found an explicit-strictness omission in the new adjacent-timestamp test's `zip()`; the intended unequal-length adjacency check now explicitly uses `strict=False`, and independent affected Ruff passes. No blocking implementation finding was observed in this affected logic.

At the final source freeze the Orchestrator reported335full-suite cases passing,174files formatted, strict mypy10scope passing and a clean staged Gitleaks scan. These are attributed Orchestrator execution results; this reviewer's separately executed331full-suite/43affected-suite/55governance checks remain identified above. Independent staged comparison found changes only in the five already reviewed catalog/runtime/schema and catalog/runtime-test paths; all73current source/config/policy Git blobs match canonical working-copy bytes. No source path was added or removed. Staged diff whitespace check passed. The manifest below was refreshed from these exact staged blobs before the report was staged; no commit or attestation was created during this check.

Domain updates use bounded plain decimal strings and atomic copy/validate/commit. Invalid/crossed/empty books, duplicate refresh, sequence gaps, timestamp type/range and stale/future receive times fail closed. Canonical identities distinguish USD/USDT/USDC, reject contradictory native aliases and keep unknown/wrapped assets venue-local. The stricter final registry requires explicit per-venue memberships and literal native aliases, supported by dated named primary-source research in `docs/exchanges/ASSET_IDENTITY_EVIDENCE.md`; the source/evidence were inspected, while that author's external research was not independently repeated by this reviewer. Gemini ADA/XLM and Binance.US EUR/GBP remain quarantined. Identity scope explicitly does not prove transfer-network compatibility. Displayed exact spread/depth has bounded precision and is not executable sizing or profitability.

Runtime uses ordered book work, separate batch persistence, bounded ingress/history budgets and asynchronous capacity waits. Publication flushes a quiet final delta. Durability is attached to the published view's token rather than a newer mutation. Retirement frees book/cache/token/checkpoint maps, and cancelled queued frames cannot recreate retired streams. Catalog refresh is serialized and generation checked. Shutdown drains accepted ingress, settles remaining futures, closes remaining adapters/history/store and reports failed cleanup/uncommitted history. Stream-close errors are isolated and completed subscription tasks are supervised.

Persistence uses FULL synchronous WAL transactions, additive migration preserving legacy payloads, supported payload version checks, retained snapshot anchors/checkpoints, ID-cursor and byte-bounded reads, cooperative reconstruction limits and separate file-backed read/backup connections. Reconstructed books remain historical/stale. Backup/restore reject ordinary existing destinations and validate integrity; the precheck/create race remains the earlier low-priority concurrent-maintenance limitation, not an exclusive-create guarantee.

Adapter continuity remains venue specific: Coinbase connection envelopes include controls; Binance.US bridges buffered update ranges to authoritative REST snapshots; Kraken validates lexical-precision CRC and rejects replay/regressing source time/second snapshots; Gemini uses its full initial snapshot and inclusive ranges/nanosecond conversion; Bitstamp uses authoritative periodic anchors and source ordering without inventing a contiguous sequence/checksum. Bitstamp therefore retains a documented weaker gap-detection guarantee. Restricted venues have no enabled network path. Public metadata discovery is distinct from account eligibility and public fees from actual account rates.

API routes remain read-only and loopback-bound, use host validation/restrictive same-origin headers, and contain no private account/order/transfer path. Financial strings stay strings through JSON/DOM. Static rendering uses text nodes; fee links reject non-HTTPS/credential-bearing URLs. Catalog pages and active monitoring are bounded; cached/outage/synthetic states are explicit. Safety mode cannot enable trading.

Governance scripts perform no approval/merge. Push guard checks actual refs/ancestry including deletion/main/mixed updates; installer preserves conflicting hook policies and refuses symlink/path escape before chmod. CI remains pinned/least privilege, deterministic and secret-free. Merge audit binds latest-head successful checks, complete canonical source/report provenance, actual distinct reviewer/authors, resolved blocking findings, passed relevant evidence, security attestations, review conversations and exact owner policy approval. Sensitive changes require a separate exact PR/head owner line. Missing/unavailable/stale evidence refuses. Native process review and local hashes cannot prove an actor's honesty or replace server protections; Free/private limitations remain explicit. The draft policy is unapproved and no merge is authorized.

## Remaining evidence and operational limits

- Locked mypy installation, strict typing/global format are now independently verified. Hosted latest-head CI/security evidence remains the Orchestrator's separate delivery gate; this source review does not claim it ran before the final commit exists.
- Retention DELETE preserves reconstructability but does not itself shrink physical database/WAL files. Capacity checks count physical bytes; reaching the configured budget can require a stopped-service backup/new database or separately specified safe compaction. Do not claim automatic physical reclamation or indefinite operation at a full byte budget.
- SQLite WAL/crash behavior does not constitute an independently executed abrupt-process crash test in this review. Existing graceful restart, failed commit, replay and backup tests are separate evidence.
- Socket queues are bounded by frames and message sizes, but aggregate worst-case transport buffering is substantially larger than the application ingress byte budget. Offered 20-level synthetic loads do not prove worst-case full-depth/resource performance. Preserve load scope, achieved throughput, observed queue/latency and storage-growth limits in acceptance.
- Provider portability needs final continuation updates to README, backlog/open issues, status/handoff/session/traceability, operations and acceptance. At initial inspection several baseline sections still called implemented replay/worker improvements future scope and pointed solely to the old fixed port/two-venue startup. Historical checkpoints must remain labeled and active instructions must reflect the actual launcher/catalog/governance state.
- Public availability, legal/account eligibility, actual fee tiers, future transfer compatibility, financial returns and long-term reliability remain unproven by deterministic tests or this review. Bitrue remains disabled. No Phase2, live trading, private credentials, production release, paid plan or automatic merge authorization follows.

## Final provenance

Pending final committed-source comparison. A later attestation must enumerate **all** current `source_paths()` entries with SHA256 of canonical committed Git-blob bytes, bind the exact reviewed commit/report hash and actual PR number, and retain the actual reviewer identity `/root/final_review`. Changed source after review requires affected re-review. No attestation has been generated before that comparison.

## Reviewed canonical source manifest

The following73paths are the complete current `source_paths()` scope. SHA256 was read from staged canonical Git blobs (`git show :path`) and canonical working-copy equality checked. After4c0f4ee, the sole source difference is the independently reviewed REST discovery label in app.js; the other72source/config/policy blobs are unchanged. The tracked pre-push mode is100755. Compare committed blobs before renewing attestation.

| Path | Canonical SHA256 |
| --- | --- |
| `.editorconfig` | `4ca8381a61583d80eb96c207d454f1bbe355a76a680ab89c3c59e5106f66f52b` |
| `.env.example` | `5257616544c7761167062304ecc3f2b79b45362f2f710edcca71abb89cc282ed` |
| `.gitattributes` | `93699a1108fd9da226b06f84ee12e317f4ea4d2f18a8fd05260443fd1bf2faef` |
| `.githooks/pre-push` | `36df39308f905365d21c832443286785f4709b9019c0758bd53c52e1e8b9cecf` |
| `.github/CODEOWNERS` | `bfa5a85d74ce5867c69309031aa158bc026b7cc2a3ba648f25b28e4aca795f9b` |
| `.github/ISSUE_TEMPLATE/defect.yml` | `9ad201c64bdcf3c9704f6115405778649fd1787c7456676a551d8a0a640f030f` |
| `.github/ISSUE_TEMPLATE/work-package.yml` | `4b132855a919dc158cf7402dba9efb477827f99595bc87c32b0c3376adc25063` |
| `.github/dependabot.yml` | `c5d9cdc38cae054819e3ebc37071aafab3635a214628f6fa971fb74a87a9e3af` |
| `.github/pull_request_template.md` | `1d05514b6176791945aa0a8ce8eab28c0b336b706ea6b1248ab55ce768d33e64` |
| `.github/workflows/ci.yml` | `ae1ce4e987b4fffef20432f8ea21a6c52bc2bbe8baf7e90c5396e1bbed8fec13` |
| `.gitignore` | `84ccaa71f4ad28a88b0c71f0c15e4ec47cd119e54194332be754796181b3f541` |
| `docs/engineering/CI_CD_ARCHITECTURE.md` | `902684ea0fd9e2c0f35721a90f61a689f2b19e7bf70ea1640453c7a7b1263544` |
| `docs/engineering/GITHUB_GOVERNANCE.md` | `5036c9392e41c8ead5856471c71da113712e1904c361e6329bbba60bbde8dddf` |
| `docs/engineering/MERGE_POLICY.md` | `d28407e9c28d1dbafb1d3bcdd808eef8e418ae323c8bdf0083b5a6c91497e446` |
| `docs/engineering/QUALITY_GATES.md` | `c4100134ec3ae703ce0ba40780b5f6fb9bddb2038315c9345e3e724cb408a062` |
| `docs/project/MERGE_POLICY_PROPOSAL.md` | `99cc8710c4ab3b5ed174c0c61f060a39b4779ef3aec85bd1da923cdb8d42847b` |
| `pyproject.toml` | `a4f94937527230c94b639f7adf22d842e9cfcbd4f44de2f1508bf4f6b389c30a` |
| `requirements.lock` | `0c831697a1ce53a026587a7f80631428fdfd7d955a5795a3126405667cb47e1c` |
| `scripts/__init__.py` | `685260830c1635a79849d6ea5d5a54cb2a4af93474b61b4389b337e1735fa8b8` |
| `scripts/benchmark.py` | `068412025fb3a3dde21c5e4a624bbce5466006978cca33659582bc3381f8f7b4` |
| `scripts/benchmark_pipeline.py` | `251a1e4e57b6a29f409ac753fd116fd4bd30a3826824af5afef4895dc57044a2` |
| `scripts/browser_smoke.py` | `5119d44967afdc992780999c522e49907c3688a93aee0e1b71d71359ca8f07d7` |
| `scripts/github_governance.py` | `fa1b282a4783ecb323157ecf3dc06fb4af63ec91de3cffd26d08fd47c4cfd58c` |
| `scripts/history.py` | `35ec05a1e74590c41e9e9d3fe4e2d80849e6ae870eefec1355b1551668f962bb` |
| `scripts/install_hooks.py` | `79fcbeaa52525353f1a2c26cc1445fe9c342f3d7b267b7c882de4d2b9bba7f0d` |
| `scripts/merge_gate.py` | `cc2eed27a949131a6b44757723d49b45133dd80cdcce677dc0ed4734e82c12fb` |
| `scripts/probe_exchanges.py` | `71fb5bdaef67ba237b8abc6960a0d2affe716eaa4c67d17d45ebf0e826234456` |
| `scripts/public_dashboard_verify.py` | `b3f3a24d9be1b27b2aad83692795aa901ea4d920ec217d380ff0c88573af7240` |
| `scripts/quality_gate.py` | `19fe710e28b7bf38acb8a83b19c87f5d9ab440fb6a31a790a3faf3fbdbc0e95f` |
| `scripts/reliability.py` | `b51b347e81158dcfc08c6b1eddf95414a37df76df819539f1d2069b8d293373e` |
| `scripts/scan_secrets.py` | `178a1fc8593ecad188a6cf7c7a5110367873a1859df7bda2f724e5bcbc437ff5` |
| `scripts/soak_public.py` | `586f4ebed3832fb2b96cc4934fce1447d5f7b8e67b57c81c52e0b22ecb7488ef` |
| `scripts/validate_docs.py` | `ff192e3c01cf699ab7c27640cb9e982fc1302a2467cde1a521803598f499d705` |
| `scripts/validate_pr.py` | `c5aa6ac555608d282fd21d934a35bae96aa5827aab147c3798cc7fc2586a2a0f` |
| `src/quantaris/__init__.py` | `71409f1987187d3adcbaaa284d29b5251b1571804632b2c6aa69087a0c666404` |
| `src/quantaris/__main__.py` | `5d1c89cfa863dae3316a8aa44f5d9eebf020d9f4899ed84e101b258a9574594c` |
| `src/quantaris/adapters/__init__.py` | `ed7e78cddf6dc8b43140951c974fe4fd83c9e961c1a278e94b63d37def9e7bbb` |
| `src/quantaris/adapters/base.py` | `b183a0c3fbb15f8a31bf0b5afcffab0632abae587e728cebeed71607ecfa5d33` |
| `src/quantaris/adapters/binance_us.py` | `50a238847cebea876adf0d7e4b04f9b3e6fe5c606492e541ceefa41ae29eb606` |
| `src/quantaris/adapters/bitrue.py` | `1bab347f6ec6d9778f371159c393ab27795f26ff1804b7d7aae74331e3dcd74d` |
| `src/quantaris/adapters/bitstamp.py` | `1aac0870ee0e06af9daa9ff58d6e9aeb9ccb40b0908509fdb9a56f839f31fdd7` |
| `src/quantaris/adapters/coinbase.py` | `d63ad05fa672994187fbfbbb45b090897604ca4d370da0cc7b8f55014c3b50bc` |
| `src/quantaris/adapters/gemini.py` | `247d51ae9ec6f1ba2e22fb191b305b7c8c2d66e8b2af9a24a7b46352e8fd6532` |
| `src/quantaris/adapters/http.py` | `a871d24aac1dbda1f2acf22f173f525a7d51ce2a42fcf502ffb4655169f42c7c` |
| `src/quantaris/adapters/kraken.py` | `f20032f223392f6858c847c9aad22416ea6b2ee0e75c7fe057306c6fbabf47a2` |
| `src/quantaris/adapters/registry.py` | `27bcdec29c8ae2a9f469ac5ff5a0222041b3101001fa471d0ea5474db7b0b54e` |
| `src/quantaris/api.py` | `27e7059d33528338e50261907306b5d4c189e48560ff7cafb85c82589b467532` |
| `src/quantaris/assets.py` | `de8f85d9cd2149fe9fcace6b755e7b6202d33aa1fadb086a5f8b4d1227eeefed` |
| `src/quantaris/catalog.py` | `89fca14c906902a494a66cf5195e3326db4e3b6dd500c0c276a1b77215d06890` |
| `src/quantaris/config.py` | `fa5dc248d7d1a43befc8414de28943225672df5e3cce4978a30249d3f52a5084` |
| `src/quantaris/domain.py` | `ea2bfa1a0ce80a11ac8a3149ec7b890e95e6d327b6b5591e17c9ab13c68c7d58` |
| `src/quantaris/engine.py` | `294affb66fb240093ff4bd02eacdc3f0ec35ced9e2947ae907274ae3b8071823` |
| `src/quantaris/persistence.py` | `699c214f18f106dcbf456bbed73d2e083ddcdc56751fd5ead8cd61042cf0757e` |
| `src/quantaris/runtime.py` | `3878b36f59f047102845aa9204bad73350541aa3bed173f6a59be4c1c2a26ff6` |
| `src/quantaris/schemas.py` | `440a9f9c6b50c210ba5077ebd363639eb3705a64023a727e663117e663670c11` |
| `src/quantaris/static/app.css` | `26aab3c819e8bb5085ef59583c7d9d7cfeaafcf35e755d87a8b42148c849f78f` |
| `src/quantaris/static/app.js` | `446e6d4142d20edbe3c91539355fbef564ba6dacb9c23a61fb1f7c74cc4cf401` |
| `src/quantaris/static/icon.svg` | `7530ff5aa8419f8bb732a6d1d67e45a31cea6da7b8a5af50011e26136a43f345` |
| `src/quantaris/static/index.html` | `cfcff119f1ef7af49f93fe6e3f56675e62e451788cdb41f482b1c60a81686286` |
| `src/quantaris/storage.py` | `81cfc96d3e5eae9dcd83174c26c13c39f83b05bfe4ac7d95679e32c220b858e6` |
| `tests/fixtures/README.md` | `85914bfefe65786e1484392bc78f48866dc33ab831708d7029e5a7e47b1c21a6` |
| `tests/fixtures/coinbase_level2.json` | `629acdacd2d0482817aad32682c70dfdb776cb8f110df98349c41211b03ded02` |
| `tests/test_adapters.py` | `644e7a494d03dd9bea8ed0ead5a9e8972a650a8effb23f9affe93682c8790312` |
| `tests/test_adapters_expansion.py` | `f05b1f7a8da25d662ab78793bf98c2d2c54f5ef4afcbc7a0b00701009a9d1296` |
| `tests/test_asset_registry.py` | `a8fe3c41948b3a39cbe4d69ad5aa35f314193c4462a7eaedc3ac56bbde64427c` |
| `tests/test_catalog.py` | `5ded437c702b16586200ee67ee95d66f096c4169c7b48b6b1fa32cda31bf03b8` |
| `tests/test_dashboard.py` | `d44d583bbcfe1fcc71d8f52d05980616ce69224c2f80a19addf666bd3c01a46b` |
| `tests/test_domain.py` | `c415fc36de49b4a1fe233899219210544fcc57fb913ab0ae67a38de77fd04fdc` |
| `tests/test_governance.py` | `e1a72318fdb37a8ba696201a20a225c400d597d51d3d15eb46f7b52684e4f954` |
| `tests/test_governance_controls.py` | `69044d6ff1e1b89392e115c826f86fc478efcb5c65aad997c0e13faf47af781d` |
| `tests/test_history.py` | `856759dae844d07b0969ee364d83c447030b269331d2d7efcf968e4a09cd5149` |
| `tests/test_launcher.py` | `e1d9e26e5578f6358a5ae1cd711b3ab7509a3c52952b63fb1720ee34276285bf` |
| `tests/test_runtime.py` | `fc887cb72f2293ecae7b5b5c39a8327614df613f1dbd4d35ebb3faf4b501985e` |
