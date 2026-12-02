# Git workflow

The governance directive supersedes the master restriction on routine remote pushes. Authorized: feature branch commits/pushes, issue/PR creation, remediation and ordinary Phase 1 merges only after all gates pass. Never push directly to main, force-push or rewrite history.

1. Inspect status/remotes and preserve existing work. Create or link an issue with requirement, acceptance, dependencies, role, tests, security and definition of done.
2. Use feature/<issue>-description, fix/, security/, refactor/, docs/, test/ or perf/. Concurrent overlap requires isolated worktrees.
3. Run applicable local checks, document actual evidence and commit coherent changes.
4. Push feature branch; open PR with issue linkage, behavior, tests, security and ADRs. Request an actual independent reviewer.
5. Monitor CI and review. Record remediation task, fix root cause, rerun affected checks and obtain renewed review.
6. Verify merge eligibility against MERGE_POLICY.md. A local independent agent report does not fabricate a GitHub approval.

Current branch/remote/control evidence is in PROJECT_STATUS.md and docs/project/GITHUB_WORKFLOW_STATUS.md. The inspected private repository protection API returned 403 requiring a plan upgrade; only the owner collaborator was reported. Treat unavailable enforcement/review as a recorded merge blocker rather than bypassing it.
