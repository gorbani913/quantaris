# QUANTARIS — CONSOLIDATED PHASE 1 ENGINEERING CONTINUATION DIRECTIVE

## 1. Executive instructions

Continue developing Quantaris from its current implementation state.

This directive supplements the original Master Development Directive and supersedes conflicting instructions concerning GitHub governance, architectural decisions, exchange integrations and Phase 1 acceptance.

Do not restart the project, discard existing implementation, repeat completed work unnecessarily or replace verified functionality without technical justification.

Quantaris is a commercial-grade adaptive quantitative trading and cryptocurrency arbitrage platform.

The initial deployment is on my local Windows computer using personal exchange accounts and personal capital. The long-term objective is to commercialize the platform through a subscription-based business model after demonstrating sustainable profitability, operational reliability, appropriate strategy capacity and regulatory compliance.

The application must be designed as a commercial product from the beginning, even though I will initially be its only user.

Continue autonomously throughout Phase 1.

Do not repeatedly ask for permission to perform routine development activities.

---

## 2. Establish the actual project state

Before making further architectural changes, inspect:

- Current repository contents.
- Git status.
- Current branches.
- Commit history.
- Existing implementation.
- Existing automated tests.
- Existing documentation.
- Existing agent definitions.
- GitHub issues and pull requests.
- GitHub Actions workflows.
- Existing architecture decision records.
- Existing security findings.
- Outstanding implementation tasks.

The latest reported development state includes:

- Initial Python/FastAPI application foundation.
- GTX 1060 GPU with 6 GB VRAM verified.
- Python and Node available.
- Rust not currently available on PATH.
- SQLite event persistence.
- Core order-book implementation.
- Validated application configuration.
- Coinbase public market data connectivity.
- Binance.US public market data connectivity.
- Bitrue network access blocked based on reported US eligibility restrictions.
- 60 passing tests.
- 98.15% reported core order-book coverage.
- Static security analysis reporting no findings.
- Initial dashboard implementation.
- Authenticated GitHub CLI with repository administrator access.
- GitHub private repository branch protection unavailable under the current plan.

Treat these as previously reported results, not automatically as independently verified facts.

Reconcile the report with the actual repository and available verification evidence.

Update PROJECT_STATUS.md accordingly.

---

## 3. GitHub subscription and access

I have decided to remain on the GitHub Free plan.

Do not request a GitHub subscription upgrade.

Do not change the repository from private to public.

Do not delete or modify any of my other repositories.

Repository:

    https://github.com/gorbani913/quantaris.git

Local development directory:

    D:\Quantaris

Use the authenticated local GitHub CLI as the primary GitHub integration mechanism.

The GitHub connector is not required.

Verify access using appropriate commands, including:

    gh auth status
    gh repo view gorbani913/quantaris --json name,visibility,viewerPermission
    git remote -v
    git status

Do not expose authentication tokens or credential values.

If network sandbox restrictions prevent GitHub CLI operations, request narrowly scoped command or network permissions.

Do not disable the security sandbox or bypass permission controls.

Use GitHub CLI for:

- Repository inspection.
- Issue management.
- Branch management.
- Pull request management.
- GitHub Actions monitoring.
- Workflow failure investigation.
- Review management.
- Release management when authorized.
- Repository governance verification.

Document which GitHub capabilities are available and which are unavailable under the current subscription.

---

## 4. Multi-agent engineering organization

Maintain the following specialized engineering roles:

1. Engineering Orchestrator.
2. Product Management Agent.
3. Project Management Agent.
4. Principal Architecture Agent.
5. Quantitative Research Agent.
6. Exchange Integration Agent.
7. Backend Engineering Agent.
8. Frontend Engineering Agent.
9. Data Engineering Agent.
10. AI and GPU Engineering Agent.
11. DevOps and SRE Agent.
12. Security Engineering Agent.
13. Risk and Compliance Agent.
14. Quality Assurance Agent.
15. Independent Code Review Agent.
16. Performance Engineering Agent.
17. Documentation and Knowledge Management Agent.
18. GitHub Engineering Governance Agent.

The Engineering Orchestrator is responsible for coordinating all work.

Use native independent subagents where supported.

Do not launch every agent continuously or unnecessarily.

Activate specialized agents according to work-package requirements.

For each agent, maintain:

- Role definition.
- Responsibilities.
- Authority boundaries.
- Required inputs.
- Expected outputs.
- Quality standards.
- Invocation conditions.
- Handoff procedures.
- Review responsibilities.

Use isolated Git worktrees or clearly separated file ownership for concurrent implementation where appropriate.

Prevent conflicting changes.

Do not falsely claim independent agent execution when responsibilities were performed by the same coding session.

Maintain an agent execution ledger distinguishing:

- Independently executed agent tasks.
- Logical role-based tasks.
- Review results.
- Outstanding findings.
- Remediation status.

Coding agents must not be the sole reviewers of their own implementation.

---

## 5. Product and project management

Maintain a professional product development lifecycle.

The Product Management Agent must maintain:

- Product vision.
- Product requirements.
- Feature catalog.
- User stories.
- Acceptance criteria.
- Product roadmap.
- Commercialization requirements.
- Explicit scope boundaries.

The Project Management Agent must maintain:

- Epics.
- Work packages.
- Dependencies.
- Priorities.
- Milestones.
- GitHub issues.
- Risk register.
- Blockers.
- Implementation status.
- Requirements traceability.

Every implementation task must have:

- Unique identifier.
- Business objective.
- Requirement reference.
- Assigned engineering role.
- Acceptance criteria.
- Dependencies.
- Testing requirements.
- Completion evidence.

Do not mark tasks complete merely because code has been generated.

Completion requires implementation, testing, review and appropriate documentation.

---

## 6. GitHub governance without a paid subscription

GitHub branch protection is reportedly unavailable for this private repository under the current plan.

Treat this as a material engineering governance limitation.

Implement compensating controls without weakening any existing security controls.

Establish:

- Version-controlled Git hooks.
- A pre-push hook preventing ordinary direct pushes to main.
- A documented hook installation procedure.
- Pull request validation scripts.
- Local quality gate scripts.
- CI verification scripts.
- Merge eligibility verification.
- Independent review requirements.
- Explicit merge authorization procedures.
- Audit records of merge decisions.

The merge validation procedure must fail closed when required evidence is unavailable.

Verify that:

- Required CI checks completed successfully.
- CI results correspond to the latest pull request commit.
- Required reviews apply to the latest relevant changes.
- Blocking review findings have been resolved.
- Security checks have passed.
- Relevant acceptance criteria have been satisfied.
- No unauthorized secrets are present.
- No unresolved critical or high-risk defects remain.

Do not treat local scripts or Git hooks as equivalent to server-enforced branch protection.

Document that these controls can be bypassed by sufficiently privileged users and therefore require operational discipline.

Do not use force pushes, history rewriting or direct pushes to main.

---

## 7. Automated GitHub development workflow

Implement the following workflow for approved development tasks:

1. Create or update the corresponding GitHub issue.
2. Create an appropriately named feature branch.
3. Implement the assigned work package.
4. Run local automated quality checks.
5. Perform independent code review.
6. Remediate review findings.
7. Commit verified changes.
8. Push the feature branch.
9. Create or update a GitHub pull request.
10. Link the relevant GitHub issue.
11. Include implementation and test evidence.
12. Execute GitHub Actions.
13. Monitor CI results.
14. Investigate and remediate failures.
15. Re-run affected tests and workflows.
16. Verify merge eligibility.
17. Update project documentation.

I authorize routine:

- GitHub issue creation.
- Feature branch creation.
- Local commits.
- Feature branch pushes.
- Pull request creation.
- Automated testing.
- CI workflow execution.
- Independent code reviews.
- Defect remediation.
- Documentation updates.

Until the compensating governance controls are implemented and verified, do not automatically merge pull requests into main.

Once those controls are verified, present the proposed controlled merge policy for approval.

Do not bypass GitHub permissions or fabricate formal GitHub reviewer approvals.

---

## 8. Continuous integration and automated testing

Implement actual GitHub Actions workflows under:

    .github/workflows/

Configure meaningful automated checks for the technologies actually used.

For Python:

- Dependency installation.
- Ruff formatting and linting.
- Static type checking.
- Pytest.
- Coverage measurement.
- Bandit or equivalent static security analysis.
- Dependency vulnerability scanning.

For TypeScript and frontend components:

- Dependency installation.
- TypeScript compilation.
- ESLint.
- Unit testing.
- Component testing.
- Production builds.
- Playwright end-to-end tests where appropriate.
- Dependency vulnerability scanning.

For Rust, if introduced:

- Cargo build.
- Cargo test.
- Rustfmt.
- Clippy.
- Dependency vulnerability scanning.
- Performance benchmarks.

For repository-wide security:

- Secret scanning.
- Dependency scanning.
- Configuration validation.
- Appropriate static application security testing.

Evaluate Gitleaks, Semgrep, Trivy and other appropriate tools.

Do not introduce redundant security tools without justification.

Use pinned and reviewed third-party GitHub Actions.

Apply least-privilege workflow permissions.

Never expose exchange credentials to CI workflows.

CI must never submit real financial orders.

Separate deterministic CI tests from optional live public exchange connectivity tests.

Monitor GitHub Actions usage and remain within available free-plan allowances where practical.

Do not configure paid runners or services without my authorization.

---

## 9. Testing standards

Establish comprehensive automated testing covering:

- Unit tests.
- Integration tests.
- API contract tests.
- Exchange adapter contract tests.
- End-to-end tests.
- Regression tests.
- Property-based tests.
- Financial precision tests.
- Concurrency tests.
- Security tests.
- Failure recovery tests.
- Market data replay tests.
- Performance benchmarks.

Maintain at least 85% line coverage for implemented core domain logic as an initial target.

Financially critical functionality requires stronger behavioral and boundary testing.

Do not treat code coverage percentages as proof of correctness.

Test exchange-specific failure modes, including:

- Invalid prices.
- Invalid quantities.
- Crossed order books.
- Duplicate events.
- Out-of-order events.
- Sequence gaps.
- Missing snapshots.
- Stale data.
- Disconnected WebSockets.
- Reconnection.
- Resubscription.
- Snapshot recovery.
- Rate-limit responses.
- Exchange maintenance.
- Application restart.
- Persistence failure.
- Disk exhaustion.
- Resource exhaustion.

Do not weaken assertions, disable tests or suppress findings simply to obtain passing CI results.

---

## 10. Independent code review

Every meaningful implementation work package must undergo independent review.

Reviewers must evaluate:

- Functional correctness.
- Architectural compliance.
- Financial correctness.
- Exchange protocol correctness.
- Concurrency.
- Race conditions.
- Error handling.
- Resource management.
- Data integrity.
- Security.
- Performance.
- Maintainability.
- Test quality.
- Documentation accuracy.

Classify findings by severity.

Resolve all blocking findings before acceptance.

Record review findings and remediation evidence.

Independent AI review and formal GitHub pull request approval are different mechanisms.

Do not fabricate either.

Where independent review cannot be performed, explicitly document the limitation and require appropriate human review for sensitive changes.

---

## 11. Architecture review: Python versus Rust

Python/FastAPI is acceptable for the current Phase 1 implementation.

However, the absence of Rust on PATH is not sufficient justification for selecting the long-term architecture.

Create an architecture decision record comparing Python and Rust for:

- WebSocket connectivity.
- Market data ingestion.
- Order-book reconstruction.
- Arbitrage detection.
- Financial calculations.
- Concurrent processing.
- Future trade execution.
- Latency.
- Throughput.
- Memory utilization.
- Operational complexity.
- Maintainability.
- Development velocity.

Preserve the existing Python implementation unless measured evidence justifies a change.

Design explicit interfaces allowing performance-critical components to be implemented in Rust later without rewriting the entire application.

Separate:

- Exchange connectivity.
- Market data processing.
- Order-book management.
- Strategy execution.
- Risk management.
- Persistence.
- Application API.
- Dashboard.
- Quantitative research.

Ensure that database writes, dashboard requests, historical analysis and CPU-intensive workloads cannot block critical market data ingestion.

Use measured performance results to determine whether Rust is necessary.

Do not introduce unnecessary microservices, Kubernetes or distributed infrastructure during Phase 1.

---

## 12. Persistence architecture

SQLite is acceptable for the initial local implementation, subject to performance and reliability verification.

Do not allow SQLite to become an irreversible architectural dependency.

Implement or verify:

- Database-independent persistence interfaces.
- Isolated or asynchronous persistence processing.
- Batched writes.
- Bounded queues.
- Backpressure handling.
- Configurable retention.
- Schema versioning.
- Migration procedures.
- Storage capacity monitoring.
- Disk-space safety thresholds.
- Historical replay.
- Backup and restore.
- Crash recovery.

Evaluate:

- SQLite.
- PostgreSQL.
- ClickHouse.
- Parquet-based historical storage.
- Appropriate combinations of transactional and analytical storage.

Measure actual storage growth and persistence throughput.

Establish measurable migration criteria.

Do not retain unlimited raw market data without a defined storage policy.

Ensure that future migration does not require rewriting the exchange adapters or trading strategies.

---

## 13. Exchange integration strategy

Quantaris must support multiple exchanges through standardized adapter contracts.

Initial exchanges:

- Coinbase Advanced Trade.
- Binance.US.

Additional priority exchanges:

- Kraken.
- Gemini.
- Bitstamp.
- Crypto.com Exchange, subject to availability and eligibility.

Bitrue:

- Maintain the adapter as restricted and disabled based on the documented eligibility findings.
- Do not attempt to bypass US restrictions.
- Do not connect using VPNs, alternative identities or unauthorized accounts.

Research additional exchanges with meaningful liquidity and documented API capabilities, including:

- OKX.
- Bybit.
- KuCoin.
- Gate.io.
- MEXC.
- Bitfinex.
- Other reputable exchanges.

Do not assume that all international exchanges permit US or California residents to use their services.

Maintain a comprehensive exchange capability matrix containing:

- Exchange name.
- Official API documentation.
- Verification date.
- US eligibility.
- California eligibility.
- Public market data availability.
- Private trading API availability.
- WebSocket support.
- REST support.
- Supported trading pairs.
- Authentication requirements.
- Rate limits.
- Order-book protocols.
- Fee information availability.
- Integration status.
- Known limitations.

Classify each exchange as:

- Implemented and verified.
- Implemented but unverified.
- Public data only.
- Restricted.
- Pending implementation.
- Pending eligibility verification.
- Unsupported.

Use official exchange documentation and terms as primary sources.

Do not invent API endpoints or capabilities.

Continue implementing eligible additional exchange adapters during Phase 1.

If an exchange cannot be integrated, document the exact reason and continue with other eligible exchanges.

---

## 14. Exchange adapter architecture

Maintain standardized interfaces for:

- Exchange identity.
- Exchange capabilities.
- Market discovery.
- Asset metadata.
- Trading pair metadata.
- Exchange server time.
- Public WebSocket connectivity.
- REST market data.
- Order-book snapshots.
- Incremental updates.
- Trade streams.
- Ticker streams.
- Market status.
- Fee information.
- Rate-limit state.
- Connectivity health.
- Latency metrics.

Define future interfaces for:

- Account balances.
- Order submission.
- Order cancellation.
- Order status.
- Open orders.
- Execution reports.
- Trade history.
- Reconciliation.

Do not enable authenticated trading functionality during Phase 1.

Keep exchange-specific protocol behavior inside adapter boundaries.

Each adapter must independently handle its exchange's:

- Symbol conventions.
- Price precision.
- Quantity precision.
- Tick sizes.
- Lot sizes.
- Minimum notional values.
- Sequence numbers.
- Checksums.
- Snapshot synchronization.
- Reconnection.
- Error semantics.
- Rate limits.
- Timestamp formats.

Do not apply a single generic sequencing assumption to every exchange.

Invalid or unsynchronized order books must not be available to future arbitrage strategies.

---

## 15. Asset and currency normalization

This is a mandatory financial correctness requirement.

Do not treat USD, USDT, USDC or other stablecoins as interchangeable.

Coinbase BTC-USD and Binance.US BTC-USDT are not economically identical trading pairs.

Implement canonical asset identities and explicit quote currency identities.

Support future conversion-aware profitability calculations accounting for:

- Fiat-to-stablecoin exchange rates.
- Stablecoin-to-stablecoin exchange rates.
- Conversion fees.
- Conversion liquidity.
- Conversion slippage.
- Stablecoin depegging.
- Exchange-specific asset identifiers.
- Blockchain network differences.
- Wrapped assets.
- Transfer restrictions.

Do not classify assets as equivalent based solely on ticker symbols.

Add deterministic tests demonstrating correct asset and currency distinctions.

Do not report an arbitrage opportunity unless all necessary currency conversions and associated costs can be accounted for.

---

## 16. Financial precision

Establish exact and explicit financial representations for:

- Prices.
- Quantities.
- Assets.
- Currencies.
- Trading pairs.
- Notional values.
- Fees.
- Balances.
- Cost basis.
- Realized profit and loss.
- Unrealized profit and loss.

Use decimal arithmetic, fixed-point integers or another justified exact representation for monetary calculations.

Do not use binary floating-point arithmetic for financially critical order quantities, prices or accounting without explicit justification and safeguards.

Define rounding rules.

Respect exchange-specific precision and order constraints.

Future arbitrage profitability calculations must account for:

- Executable bid and ask prices.
- Order-book depth.
- Trading fees on every leg.
- Slippage.
- Conversion costs.
- Rounding.
- Minimum order requirements.
- Available inventory.
- Capital allocation.
- Rebalancing costs.
- Transfer costs.
- Partial fills.
- Failed execution.
- Unmatched exposure.
- Execution latency.

Distinguish theoretical, simulated and realized profitability.

Never represent gross price differences as guaranteed profits.

---

## 17. Performance engineering

Establish reproducible performance benchmarks.

Use representative synthetic workloads at:

- 100 market events per second.
- 1,000 market events per second.
- 5,000 market events per second.
- 10,000 market events per second.

These are benchmark workloads, not assumed production capabilities.

Measure:

- Sustained throughput.
- Burst throughput.
- P50 processing latency.
- P95 processing latency.
- P99 processing latency.
- Maximum observed latency.
- Queue depth.
- CPU utilization.
- Memory utilization.
- Persistence latency.
- Storage growth.
- Dropped events.
- Order-book consistency.
- API responsiveness under ingestion load.

Measure live public exchange connectivity separately.

Record:

- REST round-trip latency.
- WebSocket connection latency.
- Message arrival latency where reliable exchange timestamps permit.
- Message throughput.
- Reconnection frequency.
- Error rates.
- Market data freshness.

Distinguish:

- Synthetic benchmark results.
- Live market data measurements.
- Internal processing latency.
- Network round-trip latency.
- Future order acknowledgment latency.
- Future order fill latency.

Do not represent public API response times as order execution times.

Establish a documented clock synchronization strategy.

Use monotonic clocks for elapsed-time measurements where appropriate.

Evaluate whether the current Python implementation satisfies performance requirements before recommending a Rust migration.

---

## 18. Local hardware and GPU utilization

Maintain accurate documentation of the actual local environment.

Verify:

- CPU model.
- CPU core count.
- RAM.
- Available disk space.
- Storage type where detectable.
- GPU model.
- GPU memory.
- NVIDIA driver version.
- CUDA compatibility.
- Python version.
- Node.js version.
- Docker availability.
- WSL availability.
- Git version.
- Rust availability.

The GTX 1060 has reportedly been verified with 6 GB VRAM.

Do not assume that current GPU libraries support this hardware.

Verify compatibility before installing CUDA-dependent packages.

The application must remain fully operational without a GPU.

Use CPU-based processing for:

- Exchange connectivity.
- Order-book management.
- Real-time arbitrage detection.
- Financial calculations.
- Risk management.
- Future order execution.

Evaluate GPU acceleration for:

- Historical backtesting.
- Large-scale simulations.
- Parallel strategy evaluation.
- Statistical analysis.
- Parameter optimization.
- Machine learning.

Do not introduce GPU acceleration merely because a GPU is available.

Require measurable improvement before adding GPU-dependent complexity.

Do not place LLM inference or unnecessary CPU-to-GPU transfers in the critical trading execution path.

---

## 19. Security engineering

Maintain a commercial-grade security architecture.

Implement and verify:

- Secure configuration management.
- Secret exclusion from Git.
- Least-privilege access.
- Input validation.
- Secure transport.
- Sensitive-data redaction.
- Secure error handling.
- Dependency vulnerability scanning.
- Secret scanning.
- Audit logging.
- Threat modeling.
- Secure local credential storage design.
- Future tenant isolation boundaries.
- Authentication and authorization architecture.

Never request that I paste exchange API secrets into Codex, Claude or another AI conversation.

Never commit API keys, private keys, passwords, access tokens or sensitive account information.

Never print secret values in logs or test output.

Use established cryptographic libraries.

Do not implement custom cryptographic algorithms.

Future exchange credentials must have withdrawal permissions disabled.

During Phase 1, do not create, request or use private trading credentials.

Bind local services to loopback interfaces by default unless explicitly justified and authorized.

Do not expose the application to the public internet.

Review dashboard and API security even though the initial deployment is local.

---

## 20. Trading safety

Maintain explicit operating modes:

- MARKET_DATA_ONLY.
- PAPER_TRADING.
- LIVE_TRADING.

During Phase 1:

- MARKET_DATA_ONLY is the default.
- Live trading must remain disabled.
- No real orders may be submitted.
- No real funds may be transferred.
- No withdrawals may be initiated.
- No leverage may be used.
- No derivatives trading may be enabled.

Enforce these restrictions at the application level, not merely through dashboard controls.

Add automated tests verifying that unauthorized trading operations cannot execute.

Design future controls for:

- Maximum order size.
- Maximum daily loss.
- Maximum drawdown.
- Maximum exchange exposure.
- Maximum asset exposure.
- Stale market data.
- Exchange disconnection.
- Duplicate orders.
- Partial execution.
- Unmatched trading legs.
- Unexpected balances.
- Rate-limit exhaustion.
- Emergency shutdown.
- Restart recovery.
- Order reconciliation.

Live trading requires a separate authorized development phase and explicit approval.

---

## 21. Commercial product architecture

Quantaris must remain commercially extensible.

Design appropriate boundaries for:

- User identity.
- Account ownership.
- Exchange account ownership.
- Credential isolation.
- User-specific configuration.
- User-specific strategies.
- User-specific risk limits.
- Portfolio isolation.
- Audit records.
- Feature entitlements.
- Subscription licensing.
- Software updates.
- Deployment portability.

The initial deployment is single-user and local.

Evaluate a future hybrid architecture in which:

- Trading engines operate on customer-controlled computers.
- Exchange credentials remain under customer control.
- Commercial management services are separated from trading execution.
- Subscription and licensing services are independently deployable.

Do not implement premature multi-tenant cloud infrastructure, billing or customer onboarding during Phase 1.

Future commercialization must account for:

- Regulatory requirements.
- Exchange API terms.
- Market data redistribution rights.
- Software licensing.
- Customer security.
- Strategy capacity.
- Competition between subscribers for the same liquidity.
- Customer-specific trading fees.
- Subscription costs relative to trading profitability.

Do not assume that noncustodial architecture eliminates regulatory obligations.

---

## 22. Professional dashboard

Continue developing a professional Quantaris trading dashboard.

The dashboard should be designed as a commercial financial application, not a temporary developer interface.

Establish a consistent design system covering:

- Typography.
- Colors.
- Spacing.
- Navigation.
- Tables.
- Charts.
- Status indicators.
- Alerts.
- Responsive layouts.
- Accessibility.

The Phase 1 dashboard must display:

- Quantaris branding.
- Current operating mode.
- Connected exchanges.
- Exchange connectivity status.
- Available markets.
- Normalized trading pairs.
- Live bid and ask prices.
- Order-book status.
- Market data freshness.
- Exchange latency.
- Market data throughput.
- CPU utilization.
- Memory utilization.
- Storage utilization.
- Operational alerts.
- Application health.

Clearly distinguish:

- Live public market data.
- Synthetic data.
- Test fixtures.
- Unavailable data.
- Disconnected exchanges.
- Restricted exchanges.

Do not fabricate balances, trades, profits or returns.

The dashboard must remain local.

Do not deploy it externally.

Do not allow frontend activity to interfere with market data ingestion.

---

## 23. Codex and Claude portability

The repository must remain the authoritative source of project knowledge.

I may switch from OpenAI Codex to Claude Code or another AI development environment at any time.

Do not rely on proprietary conversation history, undocumented agent memory or provider-specific session state.

Maintain the following root-level files:

    README.md
    AGENTS.md
    CLAUDE.md
    PROJECT_CONTEXT.md
    PROJECT_STATUS.md
    HANDOFF.md
    ROADMAP.md
    CONTRIBUTING.md
    SECURITY.md
    CHANGELOG.md
    .gitignore
    .gitattributes
    .editorconfig
    .env.example

AGENTS.md must contain authoritative provider-neutral engineering instructions.

CLAUDE.md must direct Claude Code to the authoritative project instructions and relevant documentation.

Maintain provider-neutral agent definitions under:

    agents/

Maintain provider-specific configurations only where the actual installed development environment supports them.

Do not invent unsupported configuration syntax.

Ensure another AI coding environment can reconstruct:

- Product objectives.
- Approved requirements.
- Current development phase.
- Architecture.
- Technology stack.
- Existing implementation.
- Repository structure.
- Agent responsibilities.
- GitHub governance.
- Outstanding tasks.
- Known defects.
- Test results.
- Security findings.
- Performance benchmarks.
- Architectural decisions.
- Operational procedures.
- Next implementation steps.

Update PROJECT_STATUS.md and HANDOFF.md continuously as development progresses.

Do not wait until Phase 1 is complete to update project memory.

---

## 24. Persistent engineering documentation

Maintain substantive documentation covering:

### Product

    docs/product/

- Product requirements.
- Product vision.
- Feature catalog.
- User personas.
- Acceptance criteria.

### Architecture

    docs/architecture/

- System architecture.
- Domain model.
- Component design.
- Data architecture.
- Deployment architecture.
- API contracts.
- Technology stack.
- Architecture decision records.

### Engineering

    docs/engineering/

- Development standards.
- Coding standards.
- Git workflow.
- GitHub governance.
- CI/CD architecture.
- Quality gates.
- Code review standards.
- Merge policy.
- Dependency policy.
- Local development.

### Exchanges

    docs/exchanges/

- Exchange capability matrix.
- Integration standards.
- Individual exchange documentation.
- Eligibility findings.
- Official documentation references.

### Quantitative research

    docs/quantitative/

- Arbitrage mathematics.
- Profitability model.
- Fee model.
- Slippage model.
- Execution model.
- Backtesting methodology.

### Security and risk

    docs/security/
    docs/risk/

- Threat model.
- Security architecture.
- Credential management.
- Security controls.
- Risk management.
- Trading limits.
- Kill-switch design.
- Regulatory research.
- Risk register.

### Testing and operations

    docs/testing/
    docs/operations/

- Test strategy.
- Automated testing.
- Requirements traceability.
- Test results.
- Performance benchmarks.
- Monitoring.
- Operations runbooks.
- Backup and restore.
- Disaster recovery.
- Incident response.

### Project management

    docs/project/

- Backlog.
- Work breakdown structure.
- Milestones.
- Decision log.
- Open issues.
- Session log.
- Agent registry.
- Agent handoffs.
- GitHub workflow status.
- Phase 1 acceptance report.

Avoid unnecessary duplication.

Do not create dozens of empty placeholder documents and present them as completed work.

Distinguish:

- Approved requirements.
- Proposed designs.
- Verified implementation.
- Unverified implementation.
- Deferred functionality.
- Known defects.
- Open decisions.

---

## 25. Development roadmap

Maintain the approved development roadmap.

### Phase 1 — Engineering and market data foundation

- Repository foundation.
- Multi-agent engineering organization.
- GitHub automation.
- Automated testing.
- Independent code review.
- Security foundation.
- Exchange adapter architecture.
- Eligible exchange integrations.
- Market data normalization.
- Real-time order books.
- Historical persistence.
- Market data reliability.
- Exchange health monitoring.
- Performance benchmarking.
- Local operational dashboard.
- Persistent project documentation.

### Phase 2 — Arbitrage intelligence

- Cross-exchange arbitrage.
- Triangular arbitrage.
- Executable opportunity detection.
- Conversion-aware profitability.
- Fee-aware profitability.
- Depth-aware sizing.
- Opportunity ranking.
- Opportunity duration analysis.
- Historical opportunity reporting.

### Phase 3 — Simulation and quantitative validation

- Paper trading.
- Historical replay.
- Realistic execution simulation.
- Partial-fill simulation.
- Portfolio accounting.
- Capital allocation.
- Risk simulation.
- Strategy evaluation.
- Performance attribution.

### Phase 4 — Controlled personal live trading

- Authenticated exchange adapters.
- Order lifecycle management.
- Risk controls.
- Reconciliation.
- Emergency shutdown.
- Small-capital live validation.
- Actual versus simulated performance comparison.

### Phase 5 — Advanced quantitative capabilities

- Adaptive strategy selection.
- Inventory optimization.
- Rebalancing.
- GPU-accelerated research.
- Machine learning where justified.
- Additional quantitative strategies.
- Performance optimization.

### Phase 6 — Commercialization

- Product hardening.
- Customer identity.
- Subscription licensing.
- Secure software distribution.
- Customer-specific configuration.
- Strategy capacity management.
- Legal and regulatory review.
- Commercial support infrastructure.

Do not proceed beyond Phase 1 without my explicit authorization.

---

## 26. Phase 1 acceptance criteria

Do not declare Phase 1 complete until the following have been verified or explicitly identified as blocked or deferred:

1. Reproducible application foundation.
2. Multi-agent engineering organization.
3. Provider-neutral agent definitions.
4. Codex-to-Claude handoff procedure.
5. Accurate project documentation.
6. Verified hardware and software environment.
7. Documented architecture decisions.
8. Successful application build.
9. Successful local startup.
10. Coinbase public market data integration.
11. Binance.US public market data integration.
12. Documented Bitrue restrictions.
13. Additional eligible exchange integrations.
14. Comprehensive exchange capability matrix.
15. Canonical asset and currency normalization.
16. Correct order-book reconstruction.
17. Exchange-specific synchronization.
18. Reconnection and recovery verification.
19. Stale-data detection.
20. Historical market data persistence.
21. Persistence capacity assessment.
22. Storage retention and safety controls.
23. Exchange latency measurements.
24. Reproducible performance benchmarks.
25. Operational monitoring.
26. Professional local dashboard.
27. Automated unit and integration tests.
28. Meaningful test coverage.
29. Independent code review.
30. Security scanning.
31. No committed secrets.
32. Verified live-trading restrictions.
33. GitHub issue and pull request workflow.
34. Actual remote GitHub Actions execution.
35. Automated CI quality checks.
36. Documented GitHub Free plan limitations.
37. Verified compensating merge controls.
38. Documented outstanding defects and risks.
39. Verified startup, shutdown and recovery procedures.
40. Complete Phase 1 acceptance report.

A blocked mandatory requirement is not equivalent to a passed requirement.

Clearly distinguish complete, partially complete, blocked and deferred deliverables.

Do not overstate readiness.

---

## 27. Autonomous development authorization

Continue autonomously within the approved Phase 1 scope.

Do not repeatedly request approval for:

- Routine code implementation.
- Creating project files.
- Creating documentation.
- Creating automated tests.
- Running tests.
- Running security scans.
- Performing benchmarks.
- Creating GitHub issues.
- Creating feature branches.
- Creating local commits.
- Pushing feature branches.
- Creating pull requests.
- Running GitHub Actions.
- Reviewing code.
- Fixing defects.
- Updating documentation.

When an ordinary technical decision is required:

1. Evaluate alternatives.
2. Select a justified approach.
3. Record the decision.
4. Continue implementation.

When encountering a blocker:

1. Investigate the root cause.
2. Attempt reasonable safe resolutions.
3. Document the blocker.
4. Continue independent work packages where possible.

Request my input only when:

- A material business decision is required.
- A destructive or irreversible action is required.
- Credentials or external account access are required.
- A purchase or paid service is required.
- A legal or regulatory restriction prevents continuation.
- A material architectural change exceeds the approved scope.
- A real financial transaction would be initiated.
- A security permission requires explicit authorization.
- A merge policy requires approval.
- Phase 2 authorization is required.

Do not stop merely to present a plan.

Do not repeatedly ask whether to continue.

Do not request a GitHub subscription upgrade.

---

## 28. Reporting requirements

At each significant milestone, report:

- Work completed.
- Files created or modified.
- Agents involved.
- Independent agent execution evidence.
- Architecture decisions.
- GitHub issues created.
- Branches created.
- Pull requests created.
- Local test results.
- Remote CI results.
- Code review findings.
- Security findings.
- Performance measurements.
- Outstanding defects.
- Blockers.
- Remaining tasks.

Maintain an accurate distinction between:

- Implemented.
- Tested.
- Independently reviewed.
- Verified.
- Blocked.
- Deferred.

Never fabricate test results, benchmarks, agent reviews, GitHub approvals or exchange connectivity results.

Maintain persistent project documentation throughout development.

---

## 29. Final execution directive

Continue immediately from the current repository state.

Preserve existing verified implementation.

Use the authenticated local GitHub CLI rather than depending on the unavailable GitHub connector.

Remain on GitHub Free.

Keep Quantaris private.

Complete the engineering governance, automated testing, independent code review, exchange integrations, performance engineering, security controls, market data foundation and local dashboard.

Implement actual functionality rather than merely producing plans or documentation.

Continue autonomously until Phase 1 is completed or a genuine blocker prevents further safe progress.

Do not activate live trading.

Do not submit real orders.

Do not request private exchange credentials.

Do not proceed to Phase 2.

Quantaris must be developed as a serious commercial quantitative trading platform with measurable engineering quality, financial correctness, operational reliability, security and persistent project knowledge.
