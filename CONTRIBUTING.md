# Contributing

Read `AGENTS.md` and the context-loading procedure before changing files. Work only within the approved phase and record task/file ownership when agents run concurrently. Preserve existing work and never commit secrets, credentials, local databases or generated market datasets.

Start from an issue with a requirement ID, measurable acceptance criteria, dependencies, engineering role, tests, security considerations and definition of done. Use a feature/fix/docs/test branch. Implement behavior and meaningful failure tests together, update contracts and docs, run local checks, then open a linked PR. Follow `docs/engineering/GIT_WORKFLOW.md` for the full flow.

An independent reviewer must evaluate each PR. CI and scanners must pass, blocking findings must be resolved, and docs must reflect actual evidence before merge. Financially critical, security architecture, hard risk limits, destructive migration, protection/gate changes and production release decisions additionally require explicit owner approval. No bypasses or manufactured approvals.

For vulnerability disclosure, follow `SECURITY.md`. Keep deterministic fixture tests separate from optional live public probes. Do not request private exchange credentials.
