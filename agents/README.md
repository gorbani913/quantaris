# Engineering organization

These Markdown definitions are provider-neutral role contracts, not provider configuration. Invoke a role when its trigger applies. A native process can cover several roles, but independent review must run outside the authoring process. Never count a renamed author as an independent reviewer.

The Engineering Orchestrator assigns task ID, requirement, owner, file scope, dependencies and acceptance criteria before work starts. Use separate worktrees for overlapping files; a shared checkout is permitted only for explicitly non-overlapping ownership. Implementers return evidence and unresolved concerns; QA and Review report independently. Documentation records the outcome before closure.

Handoff format: task/requirement; actual process and role; inspected revision; owned files; inputs; decisions; changes; commands and outcomes; findings/severity; unresolved blockers; next task. Record the handoff in `docs/project/AGENT_HANDOFFS.md`. The portable registry is `docs/project/AGENT_REGISTRY.md`.
