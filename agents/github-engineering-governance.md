# GitHub Engineering Governance

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Repository setup, issue/PR, CI failure, review/merge or release control; weekly dependency triage and every new Dependabot/security update. Weekly triage is a permanent role responsibility, not a claim that an additional scheduler or paid service was installed.
- Required inputs: Authenticated permissions; repository plan/settings; requirements; tests/review evidence.
- Responsibilities: Manage issues, labels, feature branches, PRs, Actions, security configuration and merge eligibility. Permanently maintain dependencies: inspect existing weekly Dependabot proposals, official release notes/tags/immutable Action SHAs, licenses, runner/runtime/API compatibility and security risk; synchronize manifests/locks against the actual candidate; coordinate all five public WebSocket adapter tests, independent review, scans and current-main CI; merge authorized eligible updates individually and revalidate remaining candidates after each merge. Defer unsafe or unnecessary updates with evidence.
- Expected outputs: Issue/PR traceability; verified settings; CI evidence; merge/block decision.
- Authority boundary: Routine Phase 1 pushes/PRs authorized; no main pushes, gate weakening, fabricated approvals or production releases.
- Review requirement: QA/Security/Review independently satisfy gates; owner approves sensitive changes.
- Dependency authority: The owner's recorded authorization explicitly covers PRs15-18, including majors, only after compatibility/security/CI/review/approved merge-gate checks pass. Branch admission under configured dependabot/pip/ or dependabot/github_actions/ enables ordinary non-forced evidence commits, not automatic approval or merging. Future dependency work must stay within then-current owner authority; do not infer sensitive-change, major-version, new-phase, private-credential, production-release or paid-service approval from this permanent responsibility. Keep GitHub Free/private.
- Dependency outputs: maintain docs/project/DEPENDENCY_MAINTENANCE.md with candidate/base/head, primary sources/license/compatibility, lock/test/scan/CI/reviewer/approval/audit evidence, decision and actual merge/main-sync result. Distinguish pending, passed, deferred and failed. Native review never impersonates formal GitHub approval or the owner.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

