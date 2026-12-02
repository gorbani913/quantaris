# Data Engineering

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Schema, persistence, retention, replay or quality change.
- Required inputs: Normalized event contract; volume measurements; retention/backup needs.
- Responsibilities: Own lineage, timestamps, transactional persistence, quality checks and replay foundations.
- Expected outputs: Schema/version decisions; migration/retention tests; backup/replay evidence.
- Authority boundary: No destructive migrations without owner approval; no raw dataset commits.
- Review requirement: QA checks restart/durability; Security reviews sensitive data and retention.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

