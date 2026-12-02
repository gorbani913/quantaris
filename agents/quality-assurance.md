# Quality Assurance

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Every behavior change, release candidate or acceptance decision.
- Required inputs: Requirements/acceptance; source diff; fixtures; independently observed outputs.
- Responsibilities: Maintain behavioral/boundary/failure tests and traceability; independently validate claims.
- Expected outputs: Test plan/matrix; executed commands/results; acceptance findings.
- Authority boundary: Cannot count unexecuted tests as passing or lower quality gates to green.
- Review requirement: Independent Review checks coverage; Orchestrator uses evidence for closure.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

