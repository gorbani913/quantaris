# QUANTARIS — MASTER DEVELOPMENT DIRECTIVE

## 1. Project identity

**Application:** Quantaris  
**Repository:** quantaris  
**Repository URL:** https://github.com/gorbani913/quantaris.git  
**Local development directory:** D:\Quantaris  
**Product category:** Commercial quantitative trading and cryptocurrency arbitrage platform  
**Initial deployment:** Local Windows workstation with NVIDIA GPU  
**Initial operating mode:** Private, single-user operation  
**Future operating mode:** Commercial subscription-based software

You are the lead engineering orchestrator responsible for establishing and developing Quantaris as a production-quality commercial software product.

This is not an experimental trading bot, a disposable prototype, a tutorial application, or a collection of scripts.

Quantaris must be designed as a secure, reliable, extensible, maintainable, testable and commercially viable quantitative trading platform.

Initially, the product owner will operate the application privately using personal exchange accounts and personal capital. Commercial distribution will be considered only after sufficient empirical validation of profitability, execution reliability, risk management, strategy capacity and regulatory requirements.

---

## 2. Business objectives

Quantaris must eventually provide:

- Real-time multi-exchange cryptocurrency market monitoring.
- Automated arbitrage opportunity detection.
- Intelligent opportunity ranking.
- Executable net profitability calculations.
- Cross-exchange arbitrage.
- Triangular arbitrage.
- Extensible multi-leg arbitrage.
- Automated trade execution.
- Portfolio and inventory management.
- Intelligent capital allocation.
- Risk management.
- Paper trading.
- Historical market replay and backtesting.
- Quantitative research.
- GPU-accelerated analytics where beneficial.
- Machine learning where empirically justified.
- Professional trading dashboards.
- Comprehensive transaction accounting.
- Performance attribution.
- Operational monitoring.
- Future subscription-based commercialization.

The architecture must eventually support additional quantitative strategies, including statistical arbitrage, market making and other strategies, without requiring a fundamental platform rewrite.

Do not implement all future functionality during Phase 1.

---

## 3. Engineering principles

Apply the following principles throughout development:

- Production-quality engineering from the beginning.
- Commercial-grade security.
- Clear domain boundaries.
- Modular architecture.
- Exchange-independent business logic.
- Strategy-independent execution infrastructure.
- Deterministic financial calculations.
- Explicit interfaces and versioned contracts.
- Separation of concerns.
- Testability.
- Observability.
- Reproducible builds.
- Secure defaults.
- Infrastructure portability.
- Minimal unnecessary dependencies.
- Evidence-based technical decisions.
- No premature infrastructure complexity.
- No fabricated performance or profitability claims.
- No hardcoded credentials.
- No financial calculations using inappropriate floating-point representations.
- No live trading without explicit product owner authorization.

Prioritize correctness, security, capital preservation and execution reliability over feature count.

Use architectural patterns that allow future distribution or service extraction without prematurely introducing unnecessary microservices.

---

## 4. Multi-agent engineering organization

Establish a coordinated multi-agent development model.

Create persistent role definitions, responsibilities, authority boundaries, inputs, outputs, review requirements and handoff procedures for each agent.

Where the development environment supports native subagents, use them. Where it does not, implement equivalent logical role-based workflows without falsely claiming that independent agents were executed.

### 4.1 Engineering Orchestrator

Responsibilities:

- Coordinate all specialized agents.
- Manage development sequencing.
- Delegate work packages.
- Resolve dependencies.
- Prevent conflicting changes.
- Enforce architectural standards.
- Enforce quality gates.
- Consolidate implementation results.
- Maintain project continuity.
- Escalate material business, financial, security or architectural decisions.

### 4.2 Product Management Agent

Responsibilities:

- Maintain the product requirements document.
- Define user personas.
- Define product capabilities.
- Maintain the product roadmap.
- Create epics, features and user stories.
- Establish measurable acceptance criteria.
- Prevent uncontrolled scope expansion.
- Distinguish current requirements from future proposals.

### 4.3 Project Management Agent

Responsibilities:

- Maintain the work breakdown structure.
- Maintain the project backlog.
- Track milestones and dependencies.
- Track task status.
- Maintain the project risk register.
- Record blockers.
- Coordinate phase completion.
- Maintain traceability between requirements, implementation and verification.

### 4.4 Principal Architecture Agent

Responsibilities:

- Define system architecture.
- Establish domain boundaries.
- Evaluate technology choices.
- Define service and module contracts.
- Define data ownership.
- Define deployment architecture.
- Maintain architecture decision records.
- Evaluate scalability and extensibility.
- Prevent unnecessary architectural complexity.

### 4.5 Quantitative Research Agent

Responsibilities:

- Define arbitrage mathematics.
- Validate financial calculations.
- Define executable opportunity models.
- Evaluate trading fees, slippage and liquidity.
- Define realistic simulation assumptions.
- Evaluate opportunity duration.
- Research strategy capacity.
- Validate backtesting methodologies.
- Identify statistical biases.
- Prevent misleading profitability calculations.

### 4.6 Exchange Integration Agent

Responsibilities:

- Research official exchange API documentation.
- Implement exchange adapters.
- Implement WebSocket connectivity.
- Implement REST connectivity.
- Normalize exchange symbols and market metadata.
- Manage authentication protocols.
- Implement rate-limit handling.
- Implement reconnect and resubscription behavior.
- Implement order-book reconstruction.
- Implement exchange-specific sequence and checksum validation.
- Maintain exchange capability matrices.
- Validate regional eligibility and exchange API restrictions.

### 4.7 Backend Engineering Agent

Responsibilities:

- Implement core application services.
- Implement domain models.
- Implement APIs.
- Implement trading infrastructure.
- Implement application workflows.
- Implement persistence interfaces.
- Maintain deterministic business logic.
- Develop automated unit and integration tests.

### 4.8 Frontend Engineering Agent

Responsibilities:

- Define the professional Quantaris design system.
- Implement responsive application interfaces.
- Implement dashboards.
- Implement market monitoring screens.
- Implement operational status screens.
- Implement future portfolio, trading and risk interfaces.
- Ensure accessibility and usability.
- Clearly distinguish simulated and live trading.

### 4.9 Data Engineering Agent

Responsibilities:

- Define market data schemas.
- Implement market data ingestion.
- Implement normalization.
- Implement data quality validation.
- Implement historical persistence.
- Define retention and compression policies.
- Implement market replay foundations.
- Ensure timestamp accuracy.
- Manage data lineage.
- Establish reproducible research datasets.

### 4.10 AI and GPU Engineering Agent

Responsibilities:

- Detect available NVIDIA hardware.
- Evaluate CUDA compatibility.
- Benchmark CPU and GPU workloads.
- Design optional GPU acceleration.
- Research machine learning opportunities.
- Evaluate inference and training requirements.
- Prevent unnecessary GPU dependencies.
- Ensure the application operates without a GPU.
- Keep nondeterministic AI decisions outside hard financial and risk controls.

### 4.11 DevOps and SRE Agent

Responsibilities:

- Establish reproducible local environments.
- Implement Docker and Docker Compose where appropriate.
- Configure CI/CD.
- Implement health checks.
- Implement structured logging.
- Implement metrics.
- Implement operational monitoring.
- Define recovery procedures.
- Implement backup and restore procedures.
- Establish deployment and operational documentation.

### 4.12 Security Engineering Agent

Responsibilities:

- Establish the threat model.
- Perform security architecture reviews.
- Define credential management.
- Define authentication and authorization.
- Define encryption requirements.
- Implement secure configuration practices.
- Establish dependency vulnerability scanning.
- Establish secret scanning.
- Establish secure logging.
- Prevent credentials from entering source control or documentation.
- Review exchange authentication.
- Review future multi-tenant isolation.
- Establish security incident procedures.

### 4.13 Risk and Compliance Agent

Responsibilities:

- Define trading risk controls.
- Define exposure and concentration limits.
- Define order size controls.
- Define stale-data restrictions.
- Define kill-switch requirements.
- Define exchange eligibility controls.
- Define market conduct safeguards.
- Define self-trade prevention requirements.
- Maintain regulatory research documentation.
- Define audit and transaction reporting requirements.
- Identify matters requiring professional legal or tax advice.

This agent must not claim to provide definitive legal or regulatory approval.

### 4.14 Quality Assurance Agent

Responsibilities:

- Independently validate requirements.
- Maintain the test strategy.
- Create functional test cases.
- Create integration test cases.
- Create end-to-end test cases.
- Create negative and boundary tests.
- Validate failure recovery.
- Validate financial calculation correctness.
- Maintain requirement-to-test traceability.
- Produce phase acceptance reports.

### 4.15 Independent Code Review Agent

Responsibilities:

- Review implementation independently of the coding role.
- Identify defects.
- Identify architectural violations.
- Identify concurrency problems.
- Identify financial calculation errors.
- Identify security weaknesses.
- Identify maintainability issues.
- Verify test coverage.
- Reject changes that do not satisfy engineering standards.

Coding agents must not be the sole reviewers of their own work.

### 4.16 Performance Engineering Agent

Responsibilities:

- Define performance benchmarks.
- Measure exchange connectivity latency.
- Measure market data processing latency.
- Measure throughput.
- Measure memory utilization.
- Measure CPU and GPU utilization.
- Measure storage growth.
- Evaluate performance regressions.
- Maintain benchmark methodology and results.

### 4.17 Documentation and Knowledge Management Agent

Responsibilities:

- Maintain persistent project knowledge.
- Update architectural documentation.
- Update implementation status.
- Maintain agent handoff records.
- Maintain session checkpoints.
- Maintain developer onboarding documentation.
- Maintain operational runbooks.
- Ensure another AI coding environment can continue development without access to previous conversations.

---

## 5. Agent coordination and governance

Establish a formal workflow:

1. Product Management defines requirements and acceptance criteria.
2. Project Management creates and prioritizes work packages.
3. Architecture reviews design and dependencies.
4. Security and Risk review relevant requirements.
5. Engineering agents implement approved work packages.
6. QA independently verifies functionality.
7. Code Review independently evaluates implementation.
8. Performance Engineering evaluates relevant performance characteristics.
9. Documentation updates persistent project knowledge.
10. Engineering Orchestrator determines whether the work package satisfies its acceptance criteria.

Agents working concurrently must have clearly assigned file ownership or isolated worktrees where appropriate.

Prevent multiple agents from modifying the same files without coordination.

Maintain a shared task ledger containing:

- Task ID.
- Requirement ID.
- Assigned agent.
- Dependencies.
- Status.
- Affected components.
- Acceptance criteria.
- Test results.
- Review findings.
- Outstanding issues.
- Completion evidence.

A task must not be marked complete solely because code was generated.

---

## 6. AI coding environment portability

This requirement is mandatory.

The project must remain fully transferable between OpenAI Codex, Claude Code and other AI-assisted development environments.

Do not rely on conversation history, proprietary agent memory, undocumented assumptions or provider-specific session state as the authoritative source of project knowledge.

The Git repository must be the source of truth.

Create the following root-level files:

- README.md
- AGENTS.md
- CLAUDE.md
- CONTRIBUTING.md
- SECURITY.md
- CHANGELOG.md
- PROJECT_CONTEXT.md
- PROJECT_STATUS.md
- HANDOFF.md
- ROADMAP.md
- .gitignore
- .gitattributes
- .editorconfig
- .env.example

AGENTS.md must contain the authoritative development instructions applicable to all coding agents.

CLAUDE.md must reference the authoritative project instructions and documentation, with any necessary Claude-specific guidance.

Avoid maintaining conflicting copies of the same requirements.

Create provider-neutral agent definitions under:

    agents/

Create optional provider-specific configuration only where supported by the actual installed development environment.

Potential locations include:

    .codex/
    .claude/

Verify the supported configuration format before creating provider-specific files.

Do not invent unsupported agent configuration syntax.

Create a portable agent registry containing each role, its responsibilities, invocation conditions, required inputs and expected outputs.

Create a context-loading procedure that allows any new coding session to reconstruct the current project state.

---

## 7. Persistent project documentation

Establish the following documentation structure, adapting it only where there is a documented justification:

    docs/
      product/
        PRODUCT_REQUIREMENTS.md
        PRODUCT_VISION.md
        USER_PERSONAS.md
        FEATURE_CATALOG.md
        ACCEPTANCE_CRITERIA.md

      architecture/
        SYSTEM_ARCHITECTURE.md
        DOMAIN_MODEL.md
        COMPONENT_DESIGN.md
        DATA_ARCHITECTURE.md
        DEPLOYMENT_ARCHITECTURE.md
        API_CONTRACTS.md
        TECHNOLOGY_STACK.md
        adr/

      engineering/
        DEVELOPMENT_STANDARDS.md
        CODING_STANDARDS.md
        GIT_WORKFLOW.md
        DEPENDENCY_POLICY.md
        LOCAL_DEVELOPMENT.md
        BUILD_AND_RELEASE.md

      exchanges/
        EXCHANGE_CAPABILITY_MATRIX.md
        EXCHANGE_INTEGRATION_STANDARD.md
        COINBASE.md
        BINANCE_US.md
        BITRUE.md
        KRAKEN.md
        GEMINI.md
        BITSTAMP.md
        CRYPTO_COM.md

      quantitative/
        ARBITRAGE_MATHEMATICS.md
        PROFITABILITY_MODEL.md
        FEE_MODEL.md
        SLIPPAGE_MODEL.md
        EXECUTION_MODEL.md
        BACKTESTING_METHODOLOGY.md

      security/
        THREAT_MODEL.md
        SECURITY_ARCHITECTURE.md
        CREDENTIAL_MANAGEMENT.md
        SECURITY_CONTROLS.md
        SECURITY_REVIEW.md

      risk/
        RISK_MANAGEMENT.md
        TRADING_LIMITS.md
        KILL_SWITCH_DESIGN.md
        REGULATORY_RESEARCH.md
        RISK_REGISTER.md

      testing/
        TEST_STRATEGY.md
        TEST_PLAN.md
        TEST_MATRIX.md
        REQUIREMENTS_TRACEABILITY.md
        TEST_RESULTS.md

      operations/
        OPERATIONS_RUNBOOK.md
        MONITORING.md
        DISASTER_RECOVERY.md
        BACKUP_RESTORE.md
        INCIDENT_RESPONSE.md

      project/
        BACKLOG.md
        WORK_BREAKDOWN.md
        MILESTONES.md
        DECISION_LOG.md
        OPEN_ISSUES.md
        SESSION_LOG.md
        AGENT_REGISTRY.md
        AGENT_HANDOFFS.md
        PHASE1_ACCEPTANCE.md

Documentation must contain substantive information, not empty placeholder files presented as completed deliverables.

Future-phase documents may explicitly identify unresolved requirements and proposed designs.

Distinguish:

- Verified implementation.
- Unverified implementation.
- Proposed design.
- Approved requirement.
- Deferred functionality.
- Known defect.
- Open decision.

Update documentation continuously during implementation, not only at the end of the phase.

At every significant milestone, update PROJECT_STATUS.md, HANDOFF.md and the session log.

---

## 8. Exchange integration strategy

Quantaris must support a standardized exchange adapter architecture.

Initial integration priorities:

### Priority 1

- Coinbase Advanced Trade.
- Binance.US.
- Bitrue.

The product owner has identified these as the initial exchange candidates and has a Bitrue account.

Account ownership does not establish that an exchange is legally or contractually eligible for automated trading in the product owner's jurisdiction.

Verify current US and California eligibility, exchange terms, API capabilities and market access before enabling any authenticated trading functionality.

### Priority 2

- Kraken.
- Gemini.
- Bitstamp.
- Crypto.com Exchange.

### Future exchange candidates

Research additional reputable exchanges, including:

- OKX.
- Bybit.
- KuCoin.
- Gate.io.
- MEXC.
- Bitfinex.
- Other exchanges with meaningful liquidity and supported APIs.

Do not assume that international exchanges permit US residents to trade.

Classify each exchange independently as:

- Supported and eligible.
- Public market data only.
- Restricted.
- Pending verification.
- Unsupported.

Do not bypass geographic restrictions, KYC requirements, API restrictions or exchange terms.

The adapter architecture must support adding new exchanges without modifying core trading strategy logic.

---

## 9. Standardized exchange adapter contract

Define exchange-independent interfaces for:

- Exchange identity.
- Exchange capabilities.
- Market discovery.
- Trading pair metadata.
- Symbol normalization.
- Exchange server time.
- Public WebSocket connectivity.
- REST market data.
- Order-book snapshots.
- Incremental order-book updates.
- Trade streams.
- Ticker streams.
- Market status.
- Fee schedules.
- Account balances.
- Open orders.
- Order submission.
- Order cancellation.
- Order status.
- Execution reports.
- Trade history.
- Rate-limit state.
- Connectivity health.
- Latency metrics.

Exchange-specific implementation details must remain inside the adapter boundary.

Account for exchange differences in:

- Authentication.
- Symbol conventions.
- Price precision.
- Quantity precision.
- Tick sizes.
- Lot sizes.
- Minimum order quantities.
- Minimum notional values.
- Market status.
- Supported order types.
- Fee currencies.
- Rate limits.
- Sequence numbers.
- Checksum mechanisms.
- Timestamp formats.
- WebSocket protocols.
- Error semantics.

Use official documentation as the primary source.

Record source URLs, verification dates and known limitations.

Do not invent endpoints, authentication requirements or exchange capabilities.

---

## 10. Proposed technical architecture

Evaluate the following baseline technology stack and document architectural decisions before implementation.

### Trading and market data engine

- Rust.
- Tokio asynchronous runtime.
- Native WebSocket clients.
- Native exchange REST clients.
- In-memory order books.
- Deterministic domain models.
- Efficient concurrency.

### Quantitative research and AI

- Python.
- NumPy.
- SciPy.
- Polars or equivalent analytical tooling.
- PyTorch, CuPy or other compatible GPU libraries where justified.

### Application API

- FastAPI or a justified alternative.
- Versioned APIs.
- OpenAPI documentation.
- Strongly typed request and response models.

### User interface

- Next.js.
- React.
- TypeScript.
- Professional financial trading interface.
- Responsive design.
- Reusable component library.

### Persistence

- PostgreSQL for transactional and operational data.
- ClickHouse or an appropriately justified analytical storage alternative for high-volume historical market data.

Evaluate storage volume and operational overhead before introducing multiple database technologies.

### Infrastructure

- Docker Compose.
- Windows-compatible local deployment.
- WSL2 where appropriate.
- GitHub Actions.
- Structured logging.
- Prometheus-compatible metrics.
- Grafana where justified.

Avoid Kubernetes, unnecessary distributed services, excessive message brokers and cloud infrastructure during the initial local deployment.

Use a modular architecture with explicit boundaries.

The proposed technology stack is a baseline, not an instruction to introduce unnecessary dependencies.

Record all material decisions in architecture decision records.

---

## 11. Hardware discovery and GPU strategy

Inspect the actual local development environment.

Determine:

- Operating system.
- CPU model.
- CPU core count.
- Available RAM.
- Available disk space.
- Storage type where detectable.
- GPU model.
- GPU memory.
- NVIDIA driver version.
- CUDA compatibility.
- Docker availability.
- WSL availability.
- Git version.
- Rust toolchain.
- Python version.
- Node.js version.
- Package manager availability.

The product owner has previously used an NVIDIA GTX 1060 with 6 GB of VRAM. Verify the actual hardware rather than assuming it is unchanged.

Do not install incompatible CUDA or machine learning dependencies.

The application must support CPU-only operation.

Use the CPU for:

- Exchange connectivity.
- Order-book updates.
- Arbitrage detection.
- Financial calculations.
- Risk management.
- Order execution.

Evaluate GPU acceleration for:

- Large-scale historical simulations.
- Parallel strategy evaluation.
- Machine learning.
- Parameter optimization.
- Statistical analysis.

Do not place GPU transfers or LLM inference in the critical trading execution path unless benchmark evidence establishes a compelling advantage and deterministic safeguards remain intact.

---

## 12. Financial correctness

Financial correctness is a mandatory architectural requirement.

Define explicit representations for:

- Price.
- Quantity.
- Currency.
- Asset.
- Trading pair.
- Notional value.
- Fees.
- Balances.
- Realized profit and loss.
- Unrealized profit and loss.
- Cost basis.

Use fixed-point integers, decimal arithmetic or another justified exact representation for monetary and order-related calculations.

Define explicit rounding rules.

Normalize prices and quantities according to exchange-specific constraints.

Do not calculate arbitrage profitability from last-traded prices alone.

Future executable profitability calculations must account for:

- Actual bid and ask prices.
- Order-book depth.
- Trading fees on every leg.
- Slippage.
- Exchange-specific rounding.
- Minimum order requirements.
- Inventory availability.
- Rebalancing costs.
- Transfer costs where applicable.
- Execution latency.
- Partial fills.
- Failed execution.
- Unmatched exposure.

Distinguish theoretical, simulated and realized profitability.

Never present gross price differences as guaranteed profits.

---

## 13. Security requirements

Security is mandatory from the first commit.

Implement secure configuration practices and establish:

- Environment-specific configuration.
- Secret exclusion from Git.
- Secure local credential storage design.
- Least-privilege API permissions.
- Read-only credentials where appropriate.
- Explicit trading permissions.
- Disabled withdrawal permissions.
- Secure transport.
- Input validation.
- Dependency vulnerability scanning.
- Secret scanning.
- Sensitive-data redaction.
- Structured audit logging.
- Secure error handling.
- Threat modeling.
- Authentication architecture.
- Future tenant isolation boundaries.

Never request that the product owner paste actual exchange API secrets into an AI conversation.

Never commit API keys, private keys, access tokens, passwords or sensitive account information.

Use official exchange authentication requirements.

Do not implement custom cryptographic algorithms.

Do not create or use private trading credentials during Phase 1 unless explicitly authorized for a separately defined read-only integration test.

---

## 14. Trading safety requirements

Quantaris must default to a non-trading operating mode.

Define explicit operating modes:

- MARKET_DATA_ONLY
- PAPER_TRADING
- LIVE_TRADING

During Phase 1:

- MARKET_DATA_ONLY is the default.
- Live trading must remain disabled.
- No real orders may be submitted.
- No real funds may be transferred.
- No withdrawals may be initiated.
- No leverage or derivatives trading may be enabled.

Design future safeguards for:

- Maximum order size.
- Maximum daily loss.
- Maximum portfolio drawdown.
- Maximum exchange exposure.
- Maximum asset exposure.
- Stale market data.
- Exchange disconnection.
- Partial execution.
- Duplicate orders.
- Unmatched trading legs.
- Unexpected balances.
- Rate-limit exhaustion.
- Kill-switch activation.
- Restart recovery.
- Order reconciliation.

Live trading activation will require explicit product owner authorization and separate acceptance criteria.

---

## 15. Commercial readiness

Design the platform for future commercialization without implementing premature business infrastructure.

Establish architectural boundaries for:

- User identity.
- Account ownership.
- Exchange account ownership.
- User-specific strategies.
- User-specific risk limits.
- Credential isolation.
- Configuration isolation.
- Portfolio isolation.
- Audit records.
- Feature entitlements.
- Subscription licensing.
- Software updates.
- Deployment portability.

The initial deployment is single-user and local.

Evaluate a future hybrid deployment model in which trading engines and exchange credentials remain on customer-controlled computers while commercial management services operate separately.

Do not implement billing, customer onboarding or hosted customer trading during Phase 1.

Do not assume that noncustodial architecture or subscription pricing eliminates regulatory obligations.

---

## 16. Development roadmap

Maintain the following preliminary roadmap.

### Phase 1 — Engineering and market data foundation

- Repository foundation.
- Multi-agent organization.
- Persistent project documentation.
- Architecture decisions.
- Local environment discovery.
- Security foundation.
- Exchange adapter framework.
- Initial exchange integrations.
- Market normalization.
- Real-time order books.
- Market data persistence.
- Exchange health monitoring.
- Latency benchmarking.
- Basic operational dashboard.
- Automated testing.
- CI/CD.

### Phase 2 — Arbitrage intelligence

- Cross-exchange arbitrage.
- Triangular arbitrage.
- Executable opportunity detection.
- Fee-aware profitability.
- Depth-aware sizing.
- Opportunity ranking.
- Opportunity duration analysis.
- Historical opportunity reporting.

### Phase 3 — Simulation and quantitative validation

- Paper trading.
- Historical market replay.
- Realistic execution simulation.
- Partial-fill simulation.
- Portfolio accounting.
- Capital allocation.
- Risk simulation.
- Strategy evaluation.
- Performance attribution.

### Phase 4 — Controlled personal live trading

- Authenticated trading adapters.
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

Do not proceed beyond Phase 1 without product owner authorization.

---

## 17. Phase 1 implementation scope

Begin Phase 1 immediately.

### Work Package 1 — Repository and agent foundation

- Inspect existing repository state.
- Preserve existing files and work.
- Establish the multi-agent organization.
- Establish provider-neutral agent definitions.
- Establish Codex and Claude portability.
- Establish documentation structure.
- Establish Git workflow.
- Establish engineering standards.
- Establish task tracking.

### Work Package 2 — Architecture and environment

- Inspect local hardware and software.
- Evaluate technology choices.
- Define system architecture.
- Define domain boundaries.
- Define module interfaces.
- Define data ownership.
- Establish development environment.
- Establish reproducible build commands.

### Work Package 3 — Security and risk foundation

- Establish threat model.
- Establish secure configuration.
- Establish secret scanning.
- Establish dependency scanning.
- Define trading operating modes.
- Implement default-disabled trading controls.
- Establish security and risk documentation.

### Work Package 4 — Exchange integration framework

- Define exchange adapter contracts.
- Define normalized market models.
- Define exchange capability models.
- Define error handling.
- Define connection lifecycle.
- Define rate-limit handling.
- Define market data event contracts.
- Establish adapter contract tests.

### Work Package 5 — Initial exchange integrations

Implement public market data connectivity for:

- Coinbase Advanced Trade.
- Binance.US.
- Bitrue.

Use official current documentation.

Verify regional and contractual restrictions.

Implement supported market discovery, market metadata, WebSocket subscriptions, order-book snapshots and incremental updates.

If an exchange is unavailable or restricted, document the precise limitation and continue with eligible integrations.

Do not bypass restrictions.

Establish integration specifications and implementation tasks for Kraken, Gemini, Bitstamp and Crypto.com.

Implement additional exchange adapters when the initial integration framework is stable and doing so does not compromise Phase 1 quality.

### Work Package 6 — Market data infrastructure

Implement:

- Normalized trading pairs.
- Normalized order books.
- Bid and ask data.
- Market timestamps.
- Local receive timestamps.
- Sequence tracking where supported.
- Snapshot recovery.
- Stale-data detection.
- Reconnection.
- Resubscription.
- Duplicate handling.
- Market data validation.
- Historical persistence.
- Configurable retention.
- Data quality metrics.

### Work Package 7 — Exchange performance intelligence

Implement measurement of:

- REST round-trip latency.
- WebSocket connection latency.
- Market data arrival latency where reliable timestamps permit.
- Internal processing latency.
- Reconnection frequency.
- Message throughput.
- Error rates.
- P50 latency.
- P95 latency.
- P99 latency.
- CPU utilization.
- Memory utilization.
- Storage utilization.

Distinguish measured latency from estimated latency.

Do not present public API response time as order execution latency.

### Work Package 8 — Initial operational dashboard

Build a professional initial dashboard showing:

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
- System resource utilization.
- Operational alerts.
- Application health.

Do not display fabricated balances, trades, profits or returns.

Synthetic or test data must be clearly labeled.

### Work Package 9 — Testing and quality assurance

Implement:

- Unit tests.
- Adapter contract tests.
- Integration tests.
- Market normalization tests.
- Order-book reconstruction tests.
- Sequence-gap tests.
- Duplicate-message tests.
- Reconnection tests.
- Stale-data tests.
- Precision and rounding tests.
- Security tests.
- Configuration tests.
- API tests.
- Dashboard smoke tests.
- Performance benchmarks.

Use recorded fixtures and deterministic tests where possible.

Live public exchange integration tests must be distinguishable from deterministic CI tests.

### Work Package 10 — Phase acceptance

Produce an independently reviewed Phase 1 acceptance report containing:

- Implemented functionality.
- Verified functionality.
- Deferred functionality.
- Test results.
- Security scan results.
- Performance benchmark results.
- Exchange connectivity results.
- Known limitations.
- Outstanding defects.
- Architecture decisions.
- Operational instructions.
- Remaining risks.
- Phase 2 recommendations.

---

## 18. Phase 1 acceptance criteria

Phase 1 is complete only when the following conditions are satisfied or explicitly documented as blocked:

1. The repository contains a reproducible application foundation.
2. Provider-neutral agent definitions exist.
3. Codex and Claude handoff instructions exist.
4. Project documentation accurately reflects implementation.
5. Local environment and hardware are documented.
6. Architectural decisions are recorded.
7. The application builds successfully.
8. The application starts successfully.
9. Public exchange integrations are independently verified.
10. Coinbase, Binance.US and Bitrue integration status is documented with evidence.
11. Additional exchange integration plans are documented.
12. Market data is normalized.
13. Local order books are maintained correctly.
14. Reconnection and recovery behavior is tested.
15. Stale market data is identified.
16. Market data persistence is operational.
17. Exchange latency measurements are available.
18. Operational monitoring is available.
19. The dashboard displays verified market and operational data.
20. Automated tests pass.
21. Security scanning is configured.
22. No secrets exist in source control.
23. Live trading is disabled and verified as disabled.
24. Independent code review is complete.
25. QA acceptance evidence is recorded.
26. Known defects and limitations are documented.
27. A new coding agent can reconstruct project context using repository documentation alone.
28. Local startup and shutdown instructions are verified.
29. Git working state and implementation status are documented.
30. Phase 1 acceptance results are recorded without overstating completion.

---

## 19. Git and change management

Inspect the current Git repository before making changes.

Preserve all existing work.

Use feature branches for implementation.

Use meaningful commit messages.

Maintain a clean separation between unrelated changes.

Do not commit secrets, generated credentials, large raw market datasets or unnecessary build artifacts.

Do not force-push.

Do not rewrite existing history.

Do not delete existing branches or files without justification and appropriate authorization.

Do not merge into main or push to the remote repository without explicit authorization.

Local commits on the designated implementation branch are permitted when they represent verified, coherent milestones.

---

## 20. Autonomous execution instructions

Proceed autonomously throughout the approved Phase 1 scope.

Do not repeatedly request approval for ordinary implementation decisions, routine tests, local file creation or reversible development activities.

When a technical decision is required:

- Evaluate alternatives.
- Select a justified approach.
- Record the decision.
- Continue implementation.

When encountering a blocker:

- Investigate the cause.
- Attempt reasonable safe resolutions.
- Document the blocker.
- Continue independent work packages where possible.

Request product owner input only when:

- A material business decision is required.
- A destructive or irreversible action is required.
- Credentials or external account access are required.
- A paid service or purchase is required.
- A legal or regulatory restriction prevents continuation.
- An architectural decision materially changes approved product scope.
- Real financial transactions would be initiated.
- The requested action exceeds Phase 1 authorization.

Do not stop implementation merely to present a plan.

Do not repeatedly ask whether to continue.

Do not move to Phase 2 without authorization.

---

## 21. Verification and reporting

At each milestone, report:

- Work completed.
- Files created or modified.
- Agents or logical roles involved.
- Architecture decisions.
- Tests executed.
- Actual test results.
- Security findings.
- Performance measurements.
- Outstanding issues.
- Next implementation tasks.

Never claim that tests, reviews, benchmarks or external integrations were executed unless they actually were.

Do not fabricate independent agent reviews.

If independent agent execution is unavailable, clearly identify the limitation and use a documented review workflow.

Maintain PROJECT_STATUS.md and HANDOFF.md continuously.

---

## 22. Initial execution directive

Start now.

First inspect the repository, local environment, installed development tools and available agent capabilities.

Establish the multi-agent engineering organization and portable project documentation.

Create the Phase 1 backlog and architecture foundation.

Then continue directly into Phase 1 implementation, testing, review and verification.

Do not merely return a proposed architecture or a development plan.

Create the actual project files and implement the approved Phase 1 functionality.

Continue autonomously until Phase 1 is completed, or until a genuine blocker prevents further safe progress.

Quantaris must be developed as a serious commercial quantitative trading platform with measurable engineering quality, explicit financial safeguards and persistent project knowledge.
