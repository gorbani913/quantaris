# Merge policy

Ordinary approved Phase 1 PRs may merge automatically only when all required CI/security checks pass, independent review is complete, blocking findings/conversations are resolved, acceptance evidence and docs are current, no unauthorized secrets/high-risk findings remain and branch compatibility with main is verified. Never push directly to main or bypass protections.

Explicit owner approval is additionally required for live activation, financially critical order execution, material financial methodology changes, hard risk-limit changes, credential security architecture, authentication/authorization architecture, destructive database migrations, material system architecture changes, changes to branch protection or mandatory quality gates, production releases, customer activation and anything outside the phase.

Initial repository governance setup is requested by the mandate; that does not authorize later weakening or circumvention. If protection or approving reviewer identity is unavailable, document the exact limitation and keep the PR unmerged until mandatory equivalent controls are satisfied.

A passing native review cannot fabricate GitHub approval. All evidence must identify the real revision and run/review source. Completing Phase 1 does not authorize Phase 2.
