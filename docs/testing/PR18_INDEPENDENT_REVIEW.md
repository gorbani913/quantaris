# Independent review of PR18 dependency maintenance

Actual reviewer: `/root/final_review`. PR: [18](https://github.com/gorbani913/quantaris/pull/18), issue21; local branch `feature/18-websockets-maintenance`. Authors include `/root`, `/root/exchange_adapters` and `/root/architecture_docs`; retained source includes `/root/dashboard` authorship. This reviewer authored no implementation, workflow, tests, lock or governance control in the complete source scope. Only review reports and later explicitly requested attestations are reviewer-owned.

**Disposition: no blocking finding remains for the reviewed WebSockets 17.4 and scoped PR18 source/governance changes. Recommend proceeding to committed independent provenance, exact-current-head CI/security, actual owner sensitive-head authority and the unchanged merge audit. No merge is authorized by this report.** Deferred Action candidates15-17 remain security-blocked; neither their acceptance nor a clean retained JavaScript supply chain is asserted.

## Actual scope and provenance

Reviewed every changed/new source, test, manifest and document, including the full real-transport fixture suite and public probe, dependency minimum/exact lock, branch admission diff and negative regressions, permanent Governance Agent role/policy, owner directive, current status/handoff/ledger, Action audit archive and WebSockets evidence. The working parent is the non-rewriting merge of original bot18 and maina1c0544. Root owns remote reconciliation; no direct main push, rebase or remote mutation was performed by this reviewer.

The complete `source_paths()` scope now has75 files. Compared all paths and canonical bytes to main `a1c05442cd9245772413c9c3b77d5c5f64eb17a4`:69 previously and actually reviewed source/config/policy files are unchanged; four existing paths change and two are new, as listed below. This same uninvolved reviewer performed the prior complete-source review and independently checked those unchanged bytes again. It is a continuity-backed fresh review, not a claim of newly rereading identical code or rerunning the complete 359 cases. All changed/new source was actually read. Full source and supplementary document manifests identify this snapshot; D1 committed Git blobs must be compared before attestation.

Changed existing source: `pyproject.toml`, `requirements.lock`, `scripts/quality_gate.py`, `tests/test_governance_controls.py`. Added source: `scripts/probe_websockets_compatibility.py`, `tests/test_websockets_real_transport.py`. Application adapters, book/domain, catalog, runtime, persistence, API, configuration, dashboard, CI Actions pins, merge validation and hash-bound merge policy are unchanged.

## Finding and resolution

| ID | Severity / status | Actual finding and affected recheck |
| --- | --- | --- |
| PR18-DOC01 | Medium, blocking evidence accuracy; resolved | Initial active PROJECT_STATUS/HANDOFF headers said exact-head CI, owner approval, merge/main and deployment readback were already recorded. They now explicitly mark those review-time gates PENDING and require actual execution. Independently reread both corrected headers. The maintenance ledger and report do not substitute source-stage local checks for remote or deployment completion. |

No unresolved blocking defect was found in the changed transport tests/probe, exact17.4dependency or branch-control implementation. ACT-01/02/03 remain unresolved findings of the separate deferred 15/16/17 candidates; they were not silently marked resolved by this PR.

## Official WebSockets and installed-version verification

Independently fetched the official17.4tag and versioned changelog: tag resolves to `625a59ed613ac60e60d577dd64b8641d59ecb2b1`. [Official changelog](https://github.com/python-websockets/websockets/blob/17.4/docs/project/changelog.rst) records Python >=3.11 for 17.0, exceptional context close 1011 in 17.2, receive/fragment cancellation-race fix 17.3, and the 4096-frame fragmented-message defense in 17.4. The security notice had no assigned CVE identifier; none is invented. The new maximum can reject formerly accepted over-fragmented messages, which is intentional fail-closed behavior.

[Official PyPI 17.4 metadata](https://pypi.org/pypi/websockets/17.4/json) independently confirms Python>=3.11, BSD-3-Clause and the CPython313Windows-amd64 wheel 219560 bytes/SHA256 `203e42eb77e06f85778a908b34c5ad032f34e98a68ef33920d6685c1e65a9420`. This matches the author's recorded wheel evidence. Independently verified the actually imported isolated environment is WebSockets 17.4 under `evidence/local/dependency-websockets/venv`, with matching installed license/Python metadata; package consistency passes. Quantaris remains Python 3.13. The real project requirement is now>=17.4,<18and exact resolved lock 17.4, with no other locked package changed. Merely broadening the upper bound while testing 16.1.1 was correctly avoided.

All five adapters use supported asyncio client APIs and explicit supported timeout/keepalive/size/queue keywords. No adapter repair, alternate exchange endpoint, credentials, trading path or protocol simplification was introduced. The minimum 17.4 captures the documented security fix; a clean Python advisory result is bounded evidence rather than a claim that upstream had no security notice.

## Independently executed focused checks

- `evidence/local/dependency-websockets/venv/Scripts/python.exe -B -m pytest tests/test_websockets_real_transport.py tests/test_governance_controls.py tests/test_governance.py -q`: **81 passed in 3.86 seconds**, comprising the eight actual 17.4 loopback transport cases and 73 governance cases.
- Isolated 17.4 `python -B -m pip check`: no broken requirements. Actual import path/version and distribution metadata were inspected; the source configuration still admits MARKET_DATA_ONLY.
- Scoped Ruff on the changed probe, gate and two test modules: passed. `python -B scripts/validate_docs.py`: passed portable-context, link and Action-pin checks.
- Independently invoked the real probe CLI in four invalid cases: missing `--run-public`, timeout 4, timeout 61 and timeout NaN. All returned parser exit 2 before any probe artifact; no public connection or output file was created.
- Parsed actual ten-session public evidence and verified five results/two sessions each, accepted snapshots/deltas and valid books, matching before/after fingerprints and current seven adapter/domain fingerprints. This public execution was performed by `/root/exchange_adapters`, not repeated by this reviewer. Independently compared all three archived Action audit result sets to the primary root-executed npm JSON: package counts, severities, advisory identifiers and deferred decisions match; the archive explicitly does not certify baseline Actions clean.

The Orchestrator separately reports the actual isolated candidate's editable install, pip consistency, full 359 tests in 35.60 seconds, unchanged domain 97.70% line/98.47% combined coverage gate, formatting/types/Bandit and final exact-lock advisory audit with zero known Python findings. Author evidence separately records the same eight cases on 16.1.1 and 17.4 and ten bounded public sessions. These reported executions remain attributed; this reviewer does not relabel them as new independent 359-case or live-network runs. Latest-head hosted execution is still mandatory after the final commit.

## Meaningful transport and probe behavior

The fixture suite creates real asyncio loopback servers and actual client connections, redirecting only adapter URIs. It asserts venue-specific subscription shapes/native path, preserves Gemini query text in the redirect, applies snapshots/deltas to exact domain books, fragments real JSON, exercises real ping/pong and measured keepalive latency, observes abnormal 1011 closure, invalidates the old book and obtains a new authoritative snapshot on a new connection. Cancellation and handler/client cleanup are checked. Binance's REST snapshot alone uses deterministic MockTransport. This is actual library/socket compatibility, not fake socket substitution or a claim that adapters own the application's retry scheduler.

The 17.2 exception/cancellation close-code difference is explicitly checked. Receive cancellation is tested both before the next complete message and during fragmented assembly. A safe 8 KiB/4097 one-byte-fragment case exercises the17.4security boundary and 1009 close without a memory-exhaustion exploit. The fixture has finite waits, isolated ephemeral loopback ports, no exchange credentials and no database or public-service access.

The opt-in manual probe uses only the existing five public adapter classes and known BTC-USD. It requires explicit `--run-public`, finite 5..60 second session budgets, at most two fresh sessions per venue, authoritative book validation, explicit stream/adapter cleanup and sanitized bounded validation errors. The report is successful only if every session passes and scoped source fingerprints remain unchanged. It neither discovers thousands of markets nor instantiates Engine/EventStore, manipulates processes or touches the running database. Output metadata is bounded; full untrusted responses are not recorded. Socket-close cleanup can add bounded overhead to the per-session observation budget; this is not an exact process-duration guarantee.

The author artifact honestly identifies deliberate client close/resubscription, not spontaneous outage/backoff recovery or a soak. WSS/TLS public observations complement the non-TLS loopback fixtures but do not prove long-run availability, account eligibility or execution latency. The old running collector remains a separate installed-version/database operation until an actual controlled post-merge deployment check.

## Governance and authorization

The only executable gate change extends existing branch prefixes with `dependabot/pip/` and `dependabot/github_actions/`, matching the two configured ecosystems. Actual target-main refusal precedes prefix admission; deletion and non-fast-forward/unverifiable ancestry checks remain unconditional for every ref. Negative tests cover four real bot branch names, unknown ecosystems/prefix lookalikes/tags, mixed allowed+main/deletion/unknown/non-fast-forward pushes and unchanged ordinary branch behavior. No temporary environment bypass, force option, main exception or merge validation change was added. Branch admission is permission for normal non-forced evidence commits, not a trusted-bot identity proof or a merge approval.

The existing weekly Dependabot configuration is retained. The Governance Agent's permanent responsibility is documented triage, official source/license/runtime/security assessment, truthful actual-candidate testing, individual controlled decisions, updated-main revalidation and audit/handoff. It is not a claim that an unattended agent/scheduler was installed. The actual owner specifically authorized 15-18 including majors, conditional on review, security, compatibility, current-main remote CI and unchanged controlled merge validation; it did not approve every future sensitive or major update, paid service, private account path or another phase.

Before any PR18merge, root must obtain exact final-head current-main CI/security, committed review/report provenance and actual owner authority for the sensitive dependency/governance scope through the existing hash/head-bound mechanism. Existing policy bytes and production verify_review requirements are unchanged. No native report fabricates a formal GitHub account approval or creates owner authority.

## Security scope and remaining risks

The three proposed Action updates were rejected on unresolved production-lock/shipped-code findings and remain deferred, with exact upstream sources and preconditions in DEPENDABOT_ACTION_REVIEW and DEPENDENCY_ACTION_AUDIT_RESULTS. Current CI Action pins are unchanged; none of those rejected candidate bundles is accepted by PR18. Windows-only/unshipped lock findings are not described as demonstrated Ubuntu RCE. Python pip-audit/Bandit do not audit the retained Action bundles, and retained-baseline JavaScript assessment is explicitly incomplete.

A defensible PR18security attestation is therefore limited to the reviewed WebSockets 17.4candidate, changed source/governance and actual known results: no unresolved high-risk defect was found in those accepted changes. It must not assert a zero-vulnerability JavaScript supply chain or silently clear ACT-01/02/03. Unknown/unassessed retained-baseline Action risk remains documented follow-up; any subsequently established high-risk current-source finding requires separate assessment and blocks an unqualified clearance. No risk waiver, scanner suppression, vendor patch or gate weakening is supplied by this review.

Other unchanged limits persist: finite history/storage capacity and physical WAL allocation, backup/create concurrency race, HDD/GIL/full-depth performance, limited public samples, source/local clock offsets, public-versus-private eligibility, fees/network compatibility and bypassable GitHubFree/private local controls. This dependency maintenance does not authorize a data purge, cap relaxation, paid service, order, transfer, live/paper trading, production/customer activation or Phase2. Actual local/remote main synchronization and installed dependency/deployment readback remain future operational evidence.

## Required committed checkpoint

Root may stage/commit the reviewed source and this report as D1. A new PR18attestation must then use that actual reachable commit, this unchanged report and all75 canonical source hashes, with relevant passed local criteria only. The thirteen supplementary document/evidence hashes below support manual final-head comparison. No attestation or merge authorization is generated before committed comparison.

## Supplementary reviewed document/evidence snapshot

Canonical LF SHA256; this report is excluded from its own snapshot. Later factual evidence additions require affected review rather than silently changing this inspected snapshot.

| Path | Canonical SHA256 |
| --- | --- |
| `CHANGELOG.md` | `4e7fc22484af8e81f103edb2eccf7a059a9f6f8ff6121638c0579c13aab69665` |
| `HANDOFF.md` | `9f4652b4340764efef86fe4a7c5629fc585dbd85fc3b0b82b5aaca776a9cf41c` |
| `PROJECT_STATUS.md` | `0d0df8314d949dde96e476570b62e0fffdfccba7c71b7bed963796c0317d73e2` |
| `agents/github-engineering-governance.md` | `521886763be651b2353148afd181d6507b30114fe7f6f6f30a44ff31ea8b846d` |
| `docs/engineering/DEPENDENCY_POLICY.md` | `932dd72f3cb5c3adfc38e9999c4682cff0ae5984ea42271a67fcb6a29495b78f` |
| `docs/project/AGENT_HANDOFFS.md` | `319bd6488ce6e1e85dded9e81bbaf405a0932f38e2594beb8bc5961c7ba7393b` |
| `docs/project/DEPENDENCY_MAINTENANCE.md` | `3f70a126ecbe5be453eeff0fb3f00c61f5e6e4e12f448ad4dada9fe80e169cd4` |
| `docs/project/SESSION_LOG.md` | `cf1933e73fb394fc2b51c285dbd501cc80a2137bcbd5fbd181449e881c2c29c3` |
| `docs/project/directives/DEPENDENCY_MAINTENANCE_AUTHORIZATION.md` | `d2e02976df69b096ac859a3feb9340287312a02371d9931300fd04300449c99c` |
| `docs/testing/DEPENDABOT_ACTION_REVIEW.md` | `2174b21e134864dbff6c6ec814ed7e6cdd0e3bc93f8ede5da7c901ce4b1b6ceb` |
| `docs/testing/DEPENDENCY_ACTION_AUDIT_RESULTS.json` | `0a904858e2790d0047286fdd7d7a8c565cedb4894ef950c237b61c1305ed2ff3` |
| `docs/testing/WEBSOCKETS_COMPATIBILITY.json` | `7182f2b5ee81550c2b76c55a3307c965105d3ebab50ad9e045261c8a07d43211` |
| `docs/testing/WEBSOCKETS_COMPATIBILITY.md` | `5ff4d278e8511acf2b2b5bc20a7e6e658a852c852ad32431461b3f6038d3e291` |

## Complete 75-path source/config/policy manifest

Canonical LF working bytes at the frozen review snapshot. Compare actual committed Git blobs before attestation;69 retained files were independently compared to main a1c0544 and this process's earlier actual complete-source review, with four changed existing and two new paths reviewed in full.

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
| `pyproject.toml` | `fb835bba5a5ddceb17c47b172ee569d7289807013c54c860ab49f0e1d930bd2b` |
| `requirements.lock` | `bbf771640c42f216a2280ad02b5f4bd36777dcd732f38b2dcc814470d572cd70` |
| `scripts/__init__.py` | `685260830c1635a79849d6ea5d5a54cb2a4af93474b61b4389b337e1735fa8b8` |
| `scripts/benchmark.py` | `068412025fb3a3dde21c5e4a624bbce5466006978cca33659582bc3381f8f7b4` |
| `scripts/benchmark_pipeline.py` | `251a1e4e57b6a29f409ac753fd116fd4bd30a3826824af5afef4895dc57044a2` |
| `scripts/browser_smoke.py` | `5119d44967afdc992780999c522e49907c3688a93aee0e1b71d71359ca8f07d7` |
| `scripts/github_governance.py` | `fa1b282a4783ecb323157ecf3dc06fb4af63ec91de3cffd26d08fd47c4cfd58c` |
| `scripts/history.py` | `35ec05a1e74590c41e9e9d3fe4e2d80849e6ae870eefec1355b1551668f962bb` |
| `scripts/install_hooks.py` | `79fcbeaa52525353f1a2c26cc1445fe9c342f3d7b267b7c882de4d2b9bba7f0d` |
| `scripts/merge_gate.py` | `cc2eed27a949131a6b44757723d49b45133dd80cdcce677dc0ed4734e82c12fb` |
| `scripts/probe_exchanges.py` | `71fb5bdaef67ba237b8abc6960a0d2affe716eaa4c67d17d45ebf0e826234456` |
| `scripts/probe_websockets_compatibility.py` | `b1ba5868a1b1c2aa707a569891596f9ed9ab4180fee5722ac26c806944f35319` |
| `scripts/public_dashboard_verify.py` | `b3f3a24d9be1b27b2aad83692795aa901ea4d920ec217d380ff0c88573af7240` |
| `scripts/quality_gate.py` | `878fe6975f32845af7cc1f79ee9b2cc3c34622d3835176150828e8094ec9135e` |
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
| `tests/test_governance_controls.py` | `6e6620286603b97d5dd08aac9ec5034892487f3fdfeb32c12a9aaeef5eccace6` |
| `tests/test_history.py` | `856759dae844d07b0969ee364d83c447030b269331d2d7efcf968e4a09cd5149` |
| `tests/test_launcher.py` | `e1d9e26e5578f6358a5ae1cd711b3ab7509a3c52952b63fb1720ee34276285bf` |
| `tests/test_runtime.py` | `fc887cb72f2293ecae7b5b5c39a8327614df613f1dbd4d35ebb3faf4b501985e` |
| `tests/test_websockets_real_transport.py` | `4ddfc2ec908985e029503d2b29ae3198114f76f56ba61ece8b3105d00d4f8730` |
