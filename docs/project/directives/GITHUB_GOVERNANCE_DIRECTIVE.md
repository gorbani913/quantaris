# QUANTARIS — GITHUB ENGINEERING GOVERNANCE AND AUTOMATION DIRECTIVE

## 1. Objective

Establish a fully automated, commercial-grade software development lifecycle integrated with GitHub.

The development process must automatically manage work tracking, feature branches, pull requests, continuous integration, automated testing, security scanning, independent code review, defect remediation and controlled merging.

This directive supersedes conflicting Git and change-management instructions in the original master development directive.

## 2. GitHub Governance Agent

Establish an additional specialized agent named GitHub Engineering Governance Agent.

Responsibilities:

- GitHub repository administration.
- GitHub issue management.
- Project backlog synchronization.
- Branch management.
- Pull request management.
- GitHub Actions management.
- CI/CD orchestration.
- Automated quality gates.
- Review coordination.
- Release management.
- Merge eligibility verification.
- Repository security configuration.
- Engineering metrics.
- Auditability.

Coordinate with Product Management, Project Management, QA, Security, Architecture and independent Code Review agents.

## 3. GitHub connectivity

Inspect the available GitHub integration capabilities.

Determine whether GitHub CLI, authenticated Git access, GitHub APIs or supported connectors are available.

Verify repository permissions and available GitHub features.

Do not request credentials in the AI conversation.

If authentication is required, provide the product owner with secure authentication instructions.

Do not falsely claim that repository settings have been configured when permissions or subscription limitations prevent configuration.

## 4. Repository governance

Configure, where supported:

- Protected main branch.
- Required pull requests.
- Required status checks.
- Required independent reviews.
- Prevention of force pushes.
- Prevention of unauthorized branch deletion.
- Automatic deletion of merged feature branches.
- Dependabot alerts.
- Dependabot security updates.
- Secret scanning.
- Push protection.
- GitHub Actions.
- CODEOWNERS.
- Pull request templates.
- Issue templates.
- Security vulnerability reporting.
- Least-privilege GitHub Actions permissions.

Do not weaken existing security controls to enable automation.

Document any GitHub plan limitations and implement compensating controls where possible.

## 5. Automated work management

Create and maintain GitHub issues for approved development work.

Every issue must include:

- Requirement identifier.
- Description.
- Business objective.
- Acceptance criteria.
- Dependencies.
- Assigned engineering role.
- Testing requirements.
- Security considerations.
- Definition of done.

Establish consistent labels for:

- Features.
- Defects.
- Security.
- Architecture.
- Technical debt.
- Performance.
- Documentation.
- Testing.
- Exchange integrations.
- Trading risk.
- Blockers.
- Development phases.
- Priorities.

Maintain traceability between requirements, issues, branches, commits, pull requests and test evidence.

## 6. Automated branch management

Use feature branches for implementation.

Suggested naming conventions:

- feature/issue-id-description
- fix/issue-id-description
- security/issue-id-description
- refactor/issue-id-description
- docs/issue-id-description
- test/issue-id-description
- perf/issue-id-description

Never implement ordinary feature development directly on main.

Use isolated Git worktrees when concurrent agents require separate working environments.

Prevent conflicting changes between agents.

## 7. Automated pull requests

For every completed work package:

1. Run local quality checks.
2. Commit verified changes.
3. Push the designated feature branch.
4. Create a GitHub pull request.
5. Link the corresponding GitHub issue.
6. Include implementation details.
7. Include test evidence.
8. Include security considerations.
9. Include architecture decisions where applicable.
10. Request independent reviews.
11. Monitor CI results.
12. Remediate failures and review findings.
13. Re-run affected tests.
14. Verify merge eligibility.

The product owner authorizes routine feature branch pushes and pull request creation within the approved development phase.

Do not push directly to main.

## 8. GitHub Actions

Create appropriate workflows under:

    .github/workflows/

Establish workflows for:

- Continuous integration.
- Rust build and testing.
- Python build and testing.
- Frontend build and testing.
- Integration testing.
- End-to-end testing.
- Security scanning.
- Dependency vulnerability scanning.
- Secret scanning.
- API contract validation.
- Performance regression testing.
- Documentation validation.
- Release artifact generation.

Introduce workflows incrementally as the corresponding application components become available.

Do not create placeholder workflows that report success without meaningful verification.

Use pinned and reviewed third-party GitHub Actions.

Apply least-privilege workflow permissions.

Never expose exchange credentials to untrusted pull request workflows.

CI must never submit real financial orders.

## 9. Independent code review

Every pull request must receive an independent review.

Review responsibilities include:

- Functional correctness.
- Architectural compliance.
- Financial calculation correctness.
- Security.
- Concurrency.
- Race conditions.
- Memory management.
- Error handling.
- Data integrity.
- Exchange protocol correctness.
- Performance.
- Maintainability.
- Test coverage.
- Documentation.

The coding agent must not be the sole reviewer of its own implementation.

Where native independent subagents are available, use them.

Where GitHub-integrated review agents are available and authorized, integrate them.

Do not fabricate reviewer identities, approvals or independent reviews.

If independent review is unavailable, record the limitation and require an appropriate human review before merging sensitive changes.

## 10. Automated remediation

When a quality gate fails:

- Retrieve the failure details.
- Identify the root cause.
- Create a remediation task.
- Assign the appropriate engineering agent.
- Implement the correction.
- Run relevant local tests.
- Update the pull request.
- Re-run CI.
- Obtain renewed review where required.

Continue automatically until the issue is resolved or a genuine blocker requires product owner intervention.

Never disable a failing test, weaken an assertion, suppress a security finding or lower a quality threshold merely to achieve a passing build.

## 11. Merge governance

A pull request is eligible for merging only when:

- All required CI checks pass.
- Required independent reviews are complete.
- Blocking review findings are resolved.
- Required security checks pass.
- Relevant acceptance criteria are satisfied.
- Documentation is updated.
- No unauthorized secrets are present.
- No unresolved critical or high-risk findings remain.
- The branch is compatible with main.

Enable controlled automatic merging where supported and explicitly authorized.

The product owner authorizes automatic merging of ordinary, independently verified changes within the approved development phase, provided all mandatory quality gates pass.

Require explicit product owner approval for:

- Live trading activation.
- Order execution logic designated as financially critical.
- Material changes to financial calculation methodologies.
- Changes to hard trading risk limits.
- Changes to credential security architecture.
- Changes to authentication or authorization architecture.
- Destructive database migrations.
- Material changes to system architecture.
- Changes to branch protection or mandatory quality gates.
- Production releases.
- Commercial customer activation.
- Actions outside the approved development phase.

Do not bypass required human approvals or GitHub branch protection.

## 12. Testing standards

Establish comprehensive automated testing covering:

- Unit testing.
- Integration testing.
- Contract testing.
- End-to-end testing.
- Regression testing.
- Security testing.
- Property-based testing.
- Financial precision testing.
- Concurrency testing.
- Failure recovery testing.
- Performance testing.
- Exchange adapter testing.
- Market data replay testing.

Use deterministic exchange fixtures for CI.

Separate live public exchange connectivity tests from deterministic CI tests.

Never make CI dependent on private exchange credentials or real financial transactions.

Establish meaningful coverage requirements.

Use an initial target of at least 85% line coverage for implemented core domain logic, with stronger requirements for financially critical modules.

Coverage percentages do not substitute for meaningful behavioral, boundary and failure-mode testing.

## 13. Financially critical verification

Establish additional mandatory tests for:

- Price and quantity precision.
- Fee calculations.
- Exchange-specific rounding.
- Order-book reconstruction.
- Duplicate market events.
- Out-of-order events.
- Sequence gaps.
- Stale market data.
- Arbitrage profitability calculations.
- Partial execution.
- Unmatched trading legs.
- Exposure calculations.
- Risk-limit enforcement.
- Order idempotency.
- Restart recovery.
- Reconciliation.
- Kill-switch behavior.

Introduce tests as corresponding capabilities are implemented.

Financially critical components must undergo independent quantitative, QA and security review.

## 14. Persistent documentation and portability

Maintain the following documentation:

    docs/engineering/GITHUB_GOVERNANCE.md
    docs/engineering/CI_CD_ARCHITECTURE.md
    docs/engineering/QUALITY_GATES.md
    docs/engineering/CODE_REVIEW_STANDARD.md
    docs/engineering/MERGE_POLICY.md
    docs/testing/AUTOMATED_TESTING.md
    docs/project/GITHUB_WORKFLOW_STATUS.md

Update AGENTS.md, CLAUDE.md, PROJECT_STATUS.md and HANDOFF.md with the established GitHub workflow.

The workflow must remain operational when switching between Codex, Claude Code or another development environment.

GitHub Actions and repository documentation must remain independent of the AI coding provider.

## 15. Execution directive

Implement this governance framework as part of Phase 1.

Do not merely document proposed automation.

Create actual repository configuration files, GitHub Actions workflows, issue templates, pull request templates, automated test infrastructure and quality gates.

Verify the workflows through actual execution where repository permissions and available infrastructure permit.

Continue autonomously within the approved development phase.

Do not repeatedly request approval for routine commits, feature branch pushes, pull requests, testing or defect remediation.

Report actual implementation evidence, test results, review findings, GitHub configuration status and unresolved limitations.
