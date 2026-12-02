# Quantaris agent instructions

This file is the provider-neutral development entry point. The repository is the authoritative project memory. Read it before editing or delegating.

## Load context

1. Read `PROJECT_CONTEXT.md`, `PROJECT_STATUS.md`, `HANDOFF.md`, and `ROADMAP.md`.
2. Read `docs/product/PRODUCT_REQUIREMENTS.md`, `docs/architecture/SYSTEM_ARCHITECTURE.md`, relevant ADRs, and `docs/security/THREAT_MODEL.md`.
3. Inspect `git status --short`, branch, recent commits, open issues/PRs, CI, `docs/project/BACKLOG.md`, and `docs/project/OPEN_ISSUES.md`. Preserve existing work.
4. Read the relevant role in `agents/` and `docs/project/AGENT_REGISTRY.md`; record task ownership before concurrent changes.
5. Use current source, test results and remote state to verify documentation. Do not assume an earlier session finished work.

## Mandate and authority

The approved scope is Phase 1 engineering and public market data only. Source directives are preserved under `docs/project/directives/`. The latest consolidated continuation and exchange expansion directives supersede conflicting earlier governance, architecture, integration and acceptance rules. Stay on GitHub Free, keep the repository private and use authenticated local gh. Routine Phase 1 development, testing, feature pushes, PR creation and remediation are authorized. Implement and verify compensating hooks and fail-closed merge controls, then present the concrete controlled merge policy for explicit owner approval. Do not automatically merge until that approval exists. Native AI reviews and formal GitHub account approvals are distinct; never fabricate either.

Do not advance to Phase 2, enable live trading, submit orders, transfer funds, request exchange secrets, add private account integrations, introduce paid services, or release to production without explicit authorization. No configuration variable may enable trading in Phase 1. `MARKET_DATA_ONLY` must fail closed. Paper trading is future scope.

## Engineering rules

- Separate domain, adapters, ingestion, persistence, API and dashboard. Exchange protocols stay behind adapters. Financial prices and quantities use validated finite decimal values, never binary floating point.
- Use public official exchange sources; record URL and verification date. Availability does not prove geographic eligibility. Never bypass regional restrictions.
- Reject invalid, crossed, stale or unsynchronized books. On a sequence gap invalidate the book and recover from an authoritative snapshot before publication.
- Record UTC source and local receive timestamps separately. Use monotonic clocks for durations. Label synthetic fixtures and estimated metrics.
- Keep secrets and local databases out of Git. Do not log credentials, tokens, sensitive account details or full untrusted response bodies. Keep local API bound to loopback.
- Use pinned dependencies and action revisions. CI must use deterministic fixtures and cannot require exchange credentials or place financial orders.
- Tests must cover behavior, boundaries and recovery; implemented core domain line coverage target is at least 85%. Never weaken gates to achieve a passing build.
- Implement only approved scope. Document justified stack choices before implementation. Do not invent provider-specific configuration.

## Collaboration and review

Use native subagents when supported and explicitly tasked by the mandate. Roles and agent processes are different: one process may enact multiple roles, but an author cannot supply its own independent approval. Assign non-overlapping files or separate worktrees. Record agent identity, role, scope, inputs, outputs, tests and remaining risks in `docs/project/AGENT_HANDOFFS.md`. Reviewer reports must identify actual files/revision inspected and findings. Do not fabricate GitHub approval identities.

## Git and quality gates

Never develop directly on `main`, force-push, rewrite shared history or bypass branch protections. Work on `feature/<issue>-<description>` or the documented fix/docs/test equivalents. Link requirement, GitHub issue, branch, commit, PR and verification evidence. Run relevant local checks before committing; push only the feature branch. PRs need tests, security considerations, documentation and independent review. Monitor CI and remediate failures. See `docs/engineering/GIT_WORKFLOW.md`, `QUALITY_GATES.md`, `CODE_REVIEW_STANDARD.md` and `MERGE_POLICY.md`.

Sensitive changes listed in `MERGE_POLICY.md` need explicit owner approval in addition to independent review. When a GitHub plan or permission blocks enforcement, document the exact limitation and keep the PR unmerged until equivalent mandatory controls can be verified. Do not present local policy as enforced remote protection.

## Evidence and continuity

Mark statements as approved requirement, implemented/unverified, verified (with evidence), proposed design, deferred, blocked or known defect. Completion requires evidence, not generated files. Never report tests, scans, connectivity, benchmarks, reviews, approvals or configuration as executed unless they were. Update `PROJECT_STATUS.md`, `HANDOFF.md`, session log, backlog and traceability at milestones. Record precise commands, actual results, commit/PR references, limitations and the next executable task. Leave enough repository context for Codex, Claude Code or a human to continue without chat history.
