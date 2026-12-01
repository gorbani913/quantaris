# GitHub governance

Policy status: approved. Actual configuration and API evidence are in docs/project/GITHUB_WORKFLOW_STATUS.md; file presence is not remote enforcement.

Protect main with PR-only changes, required CI/scanners, independent reviews, stale-review dismissal, conversation resolution and force/deletion prevention where supported. Use least-privilege Actions, CODEOWNERS, issue/PR templates, dependency updates, secret scanning/push protection and private vulnerability reporting where available. Do not weaken existing controls.

Create linked issues and consistent type/phase/priority labels; trace requirement -> issue -> branch -> commit -> PR -> test/review evidence. All routine Phase 1 feature pushes/PRs are authorized. Controlled ordinary merges require verified mandatory gates; sensitive changes need owner authority.

Observed initial limitation: private-repository protection API returned 403 indicating a plan upgrade, and only owner collaborator was available. Document exact remote response and compensating review/check procedures. Keep PRs unmerged when mandatory remote review/enforcement cannot be verified. Do not pretend an independent native review creates a separate GitHub approving identity.
