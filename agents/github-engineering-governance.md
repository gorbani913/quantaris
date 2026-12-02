# GitHub Engineering Governance

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Repository setup, issue/PR, CI failure, review/merge or release control.
- Required inputs: Authenticated permissions; repository plan/settings; requirements; tests/review evidence.
- Responsibilities: Manage issues, labels, feature branches, PRs, Actions, security configuration and merge eligibility.
- Expected outputs: Issue/PR traceability; verified settings; CI evidence; merge/block decision.
- Authority boundary: Routine Phase 1 pushes/PRs authorized; no main pushes, gate weakening, fabricated approvals or production releases.
- Review requirement: QA/Security/Review independently satisfy gates; owner approves sensitive changes.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

