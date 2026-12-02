# Quality gates

Required Python checks: dependency consistency, Ruff format/lint, strict static typing for explicit implemented scope, deterministic pytest, >=85% implemented core domain line coverage, Bandit, dependency audit and secrets. API/adapter/recovery/precision/property/browser, docs/config and repeatable benchmark checks supplement coverage. Type scope is explicit in pyproject; expand it as modules become typed, and never claim premature full-application typing.

Local full gate: `python -m scripts.quality_gate --gitleaks <verified-binary>`. Missing tools/failure stop it. Pre-push always checks ref safety; full local checks are opt-in via QUANTARIS_PRE_PUSH_QUALITY=1. Remote PR quality/security/browser CI remains mandatory. Node DOM tests and isolated real Playwright smoke test actual JavaScript; no fictitious TypeScript/Rust gates.

PR validation fetches the exact latest head and refuses missing/queued/running/stale-SHA/failed/incomplete/untrusted results. Latest retry by check ID supersedes older success. Unknown main compatibility and head races refuse. Resolve GitHub conversations and active changes-requested review in addition to native review.

Independent evidence binds actual reviewer/authors, reviewed ancestor commit, every canonical current source/config/policy hash, report hash and committed acceptance/remediation evidence. Source must already exist unchanged in the reviewed commit. Critical/high or explicitly blocking findings need resolved evidence. Missing security attestation or blocked relevant acceptance refuses. Attestation is auditable evidence, not cryptographic proof of quality or a fabricated identity.

Never weaken assertions/scanners/coverage/type scope/gates to obtain green CI. Record failures/root causes, remediate, rerun affected checks and obtain independent review. All merges await explicit owner policy approval; actual execution evidence is recorded by its performing roles.
