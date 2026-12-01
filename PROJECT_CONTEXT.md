# Project context

Quantaris is a private, single-user quantitative trading platform being built with future commercial extensibility. Repository: https://github.com/gorbani913/quantaris. Workspace: `D:\Quantaris`.

The owner authorized both directives, Phase 1 autonomous implementation, native multi-agent engineering, persistent documentation and GitHub governance. The GitHub directive takes precedence for conflicting Git management rules. Originals are under `docs/project/directives/`.

Phase 1 delivers a read-only local market monitoring system: exchange-neutral public adapters, exact order books, persistence, health/latency and a dashboard. It establishes independent review, deterministic tests, security scanning and traceable GitHub delivery. No arbitrage intelligence, paper trading, private exchange credentials or live trading is authorized in this phase.

The chosen initial architecture is a modular Python/FastAPI process, Decimal domain arithmetic, SQLite storage and a same-origin static dashboard. ADRs explain why Rust, React/Next, PostgreSQL, ClickHouse, GPUs and distributed infrastructure are deferred until justified. This is an initial technology selection within the mandate, not approval of later scope changes.

Current implementation and evidence belong in `PROJECT_STATUS.md`, `HANDOFF.md`, `docs/testing/TEST_RESULTS.md`, `docs/project/GITHUB_WORKFLOW_STATUS.md` and the acceptance report. Do not infer that requirements or design descriptions are verified functionality.
