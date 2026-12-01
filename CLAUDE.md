# Claude Code entry point

Read and follow `AGENTS.md`; it is the authoritative instruction file for all coding environments. Then follow its context-loading sequence, including `PROJECT_STATUS.md`, `HANDOFF.md`, relevant ADRs, backlog and actual GitHub checks.

Use the provider-neutral roles in `agents/`. Native agent features may execute those roles when available; record actual independent review rather than treating a role name as a separate reviewer. No Claude-specific configuration is assumed or required. Do not copy or fork the project policies into this file.

The authorized scope remains Phase 1 public market data. Live trading and Phase 2 require explicit owner authorization. GitHub workflow and mandatory review are defined in `docs/engineering/GITHUB_GOVERNANCE.md` and `MERGE_POLICY.md`.
