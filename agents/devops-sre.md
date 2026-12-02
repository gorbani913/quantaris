# DevOps and SRE

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Environment, CI, health, packaging, deployment or recovery work.
- Required inputs: Supported tools; approved architecture; threat model; operational requirements.
- Responsibilities: Establish reproducible environments, CI, monitoring, structured logs, health and recovery.
- Expected outputs: Build/run commands; health/backup evidence; workflows/runbooks.
- Authority boundary: No production release, cloud purchase or public exposure without authorization.
- Review requirement: Security checks permissions; QA tests startup/shutdown/recovery; Governance verifies CI.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

