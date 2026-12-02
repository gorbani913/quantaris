# CI/CD architecture

GitHub Actions uses Free hosted Ubuntu, read-only contents permissions and immutable reviewed action SHAs. Pull-request/manual triggers retain all required jobs while avoiding duplicate feature-push/PR runs. Pip caching keys requirements.lock. No paid runner/service or scheduled repeated workload. Record actual usage/limits rather than assume unlimited allowance.

Quality installs pinned dependencies, checks consistency, Ruff format/lint and documented strict mypy scope, deterministic pytest/core coverage, JS syntax, context/link/action pins, repeatable benchmark and wheel build. Security scans application/governance code, locked dependencies and history using pinned/checksummed Gitleaks. Browser exercises an isolated loopback fixture service using real Playwright. No private exchange keys/endpoints or financial actions.

Checkout does not persist credentials; no pull_request_target or write token executes untrusted PR code. Coverage/benchmark/wheel artifacts are development outputs, not production releases. No fictional Rust/Next/TypeScript jobs.

scripts/validate_pr.py retrieves checks/statuses for exact latest PR head, requires successful quality/security/browser, refuses incomplete/queued/stale results and rechecks head/state/main compatibility. More than one response page is explicitly refused until complete pagination is implemented.

scripts/merge_gate.py adds independent source/report hashes, resolved findings/acceptance/security evidence, real GitHub conversations/reviews and exact owner policy approval. No mutation/merge call exists. Local hooks/validators compensate for Free/private limits without pretending server enforcement. Policy approval and later merge actions remain pending; production deployment is unauthorized.
