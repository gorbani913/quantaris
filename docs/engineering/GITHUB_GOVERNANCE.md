# GitHub governance on Free/private

The continuation directive supersedes earlier automatic-merge authorization. Quantaris remains private on GitHub Free. No upgrade, public conversion, paid runner or other repository change is authorized. Local authenticated gh is primary; never print tokens. Actual settings/run evidence lives in docs/project/GITHUB_WORKFLOW_STATUS.md.

Branch protection is unavailable in the inspected Free/private configuration. Version-controlled hooks and audit scripts are compensating controls, **not server-enforced protection**. Privileged users can bypass hooks, change local config or falsify local attestations. Native independent review differs from formal GitHub account approval; neither may be fabricated.

Install from repository root: `.venv/Scripts/python -m scripts.install_hooks`. It verifies repository identity, refuses conflicting existing hooks policy, installs local core.hooksPath=.githooks and reads it back. Every checkout/user needs installation. The tracked pre-push hook refuses remote main updates, deletions, non-fast-forward/unverifiable ancestry, tag/release pushes and non-development branch names. Fetch missing objects; never force around refusal. Track the hook with executable mode for Unix.

The default hook checks refs. Set QUANTARIS_PRE_PUSH_QUALITY=1 for the full local gate using the activated development environment. `python -m scripts.quality_gate --gitleaks <verified-binary>` runs dependency consistency, format/lint/types/tests/coverage/security/dependency/docs/JS/benchmark checks plus staged/history secrets. Missing tools/failures refuse. Optional local checks never replace required remote CI and review.

`python -m scripts.validate_pr <number>` reads exact latest-head CI and refuses missing/queued/running/stale/failed/untrusted/incomplete evidence. `python -m scripts.merge_gate <number> --review-evidence <committed-json> --owner-policy-comment <actual-comment-id>` additionally verifies independent canonical source/report hashes, resolved blocking/high findings, passed relevant acceptance, security attestations, GitHub conversations/reviews and exact owner approval. Neither tool pushes, approves or merges.

All merges remain unauthorized until the owner approves the concrete MERGE_POLICY_PROPOSAL.md after controls are verified. No approval artifact is generated automatically. Proposed machine-verifiable approval uses an actual owner-authored repository issue/PR comment containing the exact proposal SHA256 approval line. That approval mechanism is itself pending approval.

Routine Phase 1 issues, feature work, PRs, CI/review/remediation remain authorized. Root coordinates remote mutations; trace requirements/issues/branches/commits/PRs/checks/reviews and actual merge decisions. No live/private trading, production release or Phase 2.
