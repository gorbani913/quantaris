# Independent governance, security and dashboard review

Reviewer process: `/root/architecture_docs`, acting as Independent Security/GitHub Governance/UI Review after completing a separate documentation work package. Date: 2026-12-01. The reviewer did not author the reviewed runtime, dashboard, governance scripts, tests, lock or workflow. The review explicitly excludes approval of this process's own policy/product/architecture documentation. No GitHub account approval is asserted.

Review basis: uncommitted workspace snapshot on base commit `314e8ba401e40fe7513757539339faaca3502942`. Per-file SHA256 identifies the inspected content; later edits require affected-scope re-review. Core runtime/financial logic is assigned to a different independent reviewer.

## Findings and remediation

| ID | Severity | Trigger and consequence | Status / evidence |
| --- | --- | --- | --- |
| GOV-01 | High | Successful protection GET with missing required checks/reviews enabled repository auto-merge; presence alone did not verify mandatory controls | Remediated: mandatory_protection validates strict contexts, review count/staleness/CODEOWNERS, admins, conversations and force/deletion controls. Independent mocked configure test confirms weak policy does not enable auto-merge; checked-in guard tests pass |
| GOV-02 | Medium | Any label Validation Failed response was reported success, including invalid rather than already-existing labels | Remediated: failed POST now GET-verifies exact label; independent mocked create+GET failure stays failure |
| GOV-03 | Medium | P1-WP IDs did not match PRD, WP1 depended on itself | Remediated: real P1 requirement map and no self dependency; body now explicitly identifies GitHub remote backlog grouping, rather than falsely calling numbers Master work packages. Requirement IDs remain authoritative across the groupings |
| GOV-04 | Medium | Existing issue PATCH result ignored; failed POST details stripped to null issue identifiers | Remediated: issue summary preserves synchronized boolean and error for both create and update. Independent mocked failed POST and PATCH runs each retain all 10 failures and diagnostics |
| BUILD-01 | High (build blocker) | Duplicate asyncio_default_fixture_loop_scope made pyproject invalid TOML | Remediated: independent tomllib parse passes |
| BUILD-02 | High (CI blocker) | Workflow invoked nonexistent tests/dashboard_smoke.cjs | Remediated: phantom command removed; meaningful pytest Node DOM test plus node syntax and real browser job remain |
| BUILD-03 | Medium | No-build-isolation install depended on unpinned build backend | Remediated in source: setuptools pinned in pyproject and requirements lock; clean remote build still requires actual CI evidence |
| UI-01 | Medium | Last response FRESH badges froze during hung poll past configured age | Remediated: monotonic freshness tick and server stale threshold; updated fake-clock DOM test advances 6000ms and observes STALE before another successful poll |
| UI-02 | Low | Fixture summary text implied public exchange connectivity | Remediated: summary explicitly says synthetic local fixture, no exchange connection |

Review decision at this snapshot: no remaining blocking code findings in this review scope after remediation and affected checks. Recommend acceptance of reviewed code subject to actual CI/security results, core independent review and mandatory remote merge controls. This is an authentic native independent report, not a GitHub account approval or authorization to bypass unavailable protection. No production/live-trading approval is provided.

## Independently executed checks

- `python -m unittest tests/test_dashboard.py -v`: one Node-backed deterministic DOM test passed, repeated after UI remediation. Validates exact decimal strings, literal hostile text, fixtures, filtering, API outage/recovery, safety-contract alert and monotonic freshness. It does not establish browser layout behavior.
- `python -m pytest tests/test_governance.py tests/test_dashboard.py -q`: 3 passed in 0.42s on final affected-scope re-run.
- `node --check src/quantaris/static/app.js`: passed.
- `python -c` tomllib parse of pyproject: initially failed duplicate key; after correction passed.
- `python -m pip check`: no broken requirements found in current local environment; not a clean-environment installation claim.
- Independent temporary mocked `configure` runs (no external calls): initially reproduced weak-protection auto-merge and false label success; after correction asserted both fixed and checked real issue requirement/dependency bodies. Final separate mocked runs confirmed both failed existing-issue PATCH and failed new-issue POST preserve synchronized=false and HTTP error diagnostics; no external calls were made.
- Optional broader `bandit -r scripts src/quantaris/static -ll`: flagged one B310 in browser_smoke's urlopen. Reviewed target is internally constructed constant loopback HTTP address plus allocated port; no attacker-controlled scheme was found. This heuristic finding is not an exploitable arbitrary URL path. Standard application scan is separately owned and no result is fabricated here.

Workflow inspected: read-only contents permission; checkout credentials not persisted; no pull_request_target, private exchange credentials, financial orders or deployment operation; deterministic checks and isolated fixture browser process; SHA-pinned actions; Gitleaks release archive checksum is verified before execution; meaningful wheel/coverage/benchmark artifacts. Actual GitHub run success is not inferred from static review.

Dashboard inspected: DOM textContent and element creation avoid untrusted HTML insertion; exact financial strings remain strings; clear fixture warning; stale/invalid books visually distinguished; API outages mark books stale and connectivity unknown. No balances/trades/profits/returns or financial controls are invented. Initial static safety banner describes intended Phase 1 contract; any conflicting API mode produces a prominent alert.

Official pin provenance was checked against [checkout commit](https://github.com/actions/checkout/commit/11d5960a326750d5838078e36cf38b85af677262), [setup-python commit](https://github.com/actions/setup-python/commit/a26af69be951a213d495a4c3e4e4022e16d87065), [upload-artifact commit](https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02) and [Gitleaks release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1). This confirms upstream provenance, not a full audit of each action's bundled dependencies. The browser could not fetch the release checksum asset independently because its redirect failed; checksum correctness/execution is left to actual download/CI evidence.

## Scope and remaining limits

No remote mutation, GitHub approval, full history secret scan, dependency vulnerability scan or real browser run was executed by this reviewer. Those outputs must be recorded by the roles actually running them. Private repository protection API and independent approving-identity limits are documented by Governance; native review does not manufacture GitHub approvals. Authenticated exchange/trading/tenant security is outside Phase 1. Local-only architecture requires continued loopback/no-private-transport tests by core QA.

## Post-commit affected-scope review

Reviewed committed revision `19cb5e5086e3bdbef1808e7788901c8a5b10faef` on 2026-12-01, plus the explicitly identified working-tree soak correction below. Original findings/rechecks above remain historical evidence; the canonical source table now hashes committed Git blob payload bytes after repository line-ending normalization rather than raw Windows checkout bytes. This avoids CRLF-only differences. SHA256 here hashes blob content, not Git's type/size object header.

Additional scope: `scripts/scan_secrets.py` and `scripts/soak_public.py`. No new GitHub account approval or remote mutation was made by this reviewer. Hosted CI success was reported by the Orchestrator; this reviewer did not independently query its run and does not use that report as a fabricated local execution result.

- Staged-secret wrapper uses argument-list subprocess calls, captures patch without printing, sends it to Gitleaks stdin with redaction, and forwards scanner exit status. An independent mocked execution confirmed exact stdin, redaction flag, exit code 23 propagation and empty stdout, with no external call. The binary path is explicitly supplied; verification of that binary remains the operator's responsibility.
- SOAK-01 (Medium, remediated): original committed soak called `engine.start()` before `try/finally`; startup failure could skip close. Working-tree correction moves startup inside cleanup protection. An independent mocked startup-failure execution observed close executing.
- SOAK-02 (Low, remediated): synchronized validity alone did not describe final freshness. Corrected output includes stale and age_ms. Independent mocked normal completion returned a valid-but-6000ms-old book as stale with age_ms 6000 and closed the engine. The test used no live public connection and wrote only into a temporary directory.
- Scoped Ruff check on both scripts passed. Governance and updated dashboard checks re-ran: 3 passed in 0.38s. No full trading reliability or soak-duration performance claim is made.

Decision: no remaining blocking finding in the reviewed governance/UI/new-script scope, including the identified soak correction. This recommendation remains conditional on final core review, actual final-revision CI/security results and real mandatory remote review/protection controls. Source changes after the digests below require affected review; documentation-only updates do not manufacture a GitHub approval.

## Canonical committed source digests

Git revision: `19cb5e5086e3bdbef1808e7788901c8a5b10faef`. Workspace comparison normalizes CRLF to LF for these repository text files; a match establishes equivalence to the inspected committed bytes, not a different code revision.

| File | SHA256 of committed blob content | Normalized workspace |
| --- | --- | --- |
| `.github/workflows/ci.yml` | `c2ffa37c06858efed4ac760de913f1a7fd2d33261aa0b9796a320f881f60a7b4` | matches committed content |
| `.github/CODEOWNERS` | `bfa5a85d74ce5867c69309031aa158bc026b7cc2a3ba648f25b28e4aca795f9b` | matches committed content |
| `.github/dependabot.yml` | `c5d9cdc38cae054819e3ebc37071aafab3635a214628f6fa971fb74a87a9e3af` | matches committed content |
| `.github/ISSUE_TEMPLATE/work-package.yml` | `4b132855a919dc158cf7402dba9efb477827f99595bc87c32b0c3376adc25063` | matches committed content |
| `.github/ISSUE_TEMPLATE/defect.yml` | `9ad201c64bdcf3c9704f6115405778649fd1787c7456676a551d8a0a640f030f` | matches committed content |
| `.github/pull_request_template.md` | `1d05514b6176791945aa0a8ce8eab28c0b336b706ea6b1248ab55ce768d33e64` | matches committed content |
| `scripts/github_governance.py` | `80df7763e5d956b9c967a07f02805ab8b3867b543a7ee80a47459db47307f888` | matches committed content |
| `scripts/validate_docs.py` | `9f485e76c54a90d3f9aead51b7983804aecaaa0671d2fc554f1f18516618b155` | matches committed content |
| `scripts/browser_smoke.py` | `28153f7d264cd3c89e0e767f3cce1de037045f05f299923d86adb579a81d3001` | matches committed content |
| `requirements.lock` | `4e69cbf8b59de68e80569d8fcbc844516b5669fccb5e5c43cd4517bfec921a62` | matches committed content |
| `pyproject.toml` | `6d3d0b8c5e3001757dd818329323dd33eea88aff3083409bf3e22fde845baa17` | matches committed content |
| `src/quantaris/static/index.html` | `b8ea36bf6e1fef2d0176ecb2fc1d2a4c57c1873fe3456e1b49ae1e3e16ad28c2` | matches committed content |
| `src/quantaris/static/app.js` | `0cfdb2bef8111e5a54ae7f9367d704e3ac62cac4a461b3e8e6d117fa1151a5eb` | matches committed content |
| `src/quantaris/static/app.css` | `7942c68b18d293d62cdebde73bca07ddac9293452b4aad308a656127d2776936` | matches committed content |
| `tests/test_dashboard.py` | `21a48e3a863b57545a63a87626a94ef4e9a4ac323b38e52ed4046444c1f7c5e5` | matches committed content |
| `tests/test_governance.py` | `6d847cc34f2ab058039af5f2f265cb646b771fd32a45165bcc91293b494023e7` | matches committed content |
| `scripts/scan_secrets.py` | `90cc6e97eb3a7934f0c329d8b1f06b7f1bb7808f08c11f4a827f1572daf9ceef` | matches committed content |
| `scripts/soak_public.py` | `9dbc4836a69929a769c59a79f09ab044904be4bb53d032d764c586cb08ab0da7` | differs; correction reviewed separately below |

Reviewed working-tree correction: `scripts/soak_public.py` normalized-content SHA256 `2cbae23d7246e5f1afbf8c7617788d772fbc1a9e2fc79c4cb1b814d99aca3abb`. Changes are startup cleanup placement plus explicit stale/age output, as described and tested above. The final commit containing these bytes must be linked by the Orchestrator.
