# Development standards

Start with a requirement and measurable acceptance criterion, record a task/owner/file scope, review architecture and safety, implement narrowly, test behavior and negative paths, obtain independent review, remediate, update evidence and close through governed PR.

Prefer a modular local system over premature services. Use exact domain types, bounded work, explicit unsupported states, cancellation-safe asynchronous I/O and deterministic fixture injection. Preserve original source/receive time and lineage. Fail closed on mode or integrity ambiguity.

Only approved Phase 1 public data may execute. No secrets in source, logs or chat. Distinguish design, implemented/unverified, verified, deferred and blocked in all claims. Each milestone updates status, handoff and session records. Follow AGENTS.md for authority and Git rules.
