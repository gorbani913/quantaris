# Security controls

| Control | Verification requirement |
| --- | --- |
| Safe startup mode | Reject PAPER_TRADING/LIVE_TRADING and invalid modes |
| No financial path | Inspect routes/adapters and test absence of order/private operations |
| Loopback scope | Runtime bind/config validation, host/origin negative tests |
| Input integrity | Nonfinite/negative/oversized/malformed event tests; atomic failure |
| Feed integrity | Gaps, duplicates, out-of-order, stale and reconnect tests |
| Browser safety | Text rendering and restrictive same-origin/security headers |
| Dependencies/source | pip-audit lock scan and bandit source scan with actual results |
| Secrets | Ignore rules plus meaningful scanner and reviewed findings |
| GitHub authority | Read-only workflow default, pinned actions, no PR credentials, review gates |
| Recovery | Persistence reopen/retention/backup and clean shutdown evidence |

Controls listed here are requirements/design until source/tests independently verify them. Actual results and remote limitations live in TEST_RESULTS.md, SECURITY_REVIEW.md and GITHUB_WORKFLOW_STATUS.md.
