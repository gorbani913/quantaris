# Quantaris

Local cryptocurrency market-data foundation. Phase 1 supports public Coinbase and Binance.US discovery, exact-decimal order books, persistent events, operational metrics and a responsive dashboard. Bitrue is blocked for the US deployment under its published terms. Arbitrage intelligence and trading are future phases.

**MARKET_DATA_ONLY is the only accepted operating mode. No order submission, credentials, transfers or private account endpoints exist. Phase 2 requires explicit owner authorization.**

On Windows with Python 3.13:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
.\.venv\Scripts\python.exe -m quantaris
```

Open http://127.0.0.1:8000. Stop with Ctrl+C. Public feeds require permitted Internet access. For an explicitly synthetic offline demonstration, set `$env:QUANTARIS_SOURCE='fixture'` before startup. `.env.example` documents settings; `.env` files are not loaded automatically. Live prices and connectivity depend on the upstream venues and network.

```powershell
.\.venv\Scripts\python.exe -m pytest --cov --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m bandit -r src -ll
.\.venv\Scripts\python.exe -m pip_audit -r requirements.lock
.\.venv\Scripts\python.exe scripts/validate_docs.py
.\.venv\Scripts\python.exe scripts/benchmark.py
```

Start any Codex, Claude Code or human session at [AGENTS.md](AGENTS.md), then [PROJECT_STATUS.md](PROJECT_STATUS.md) and [HANDOFF.md](HANDOFF.md). Architecture decisions, requirements, safety boundaries, work ledger, tests and independent reviews live in `docs/`. [Phase acceptance](docs/project/PHASE1_ACCEPTANCE.md) records verified results and limitations without implying profitability or production readiness.

The private repository's current GitHub plan does not support branch protection or hosted secret scanning. Supported controls and compensating CI checks are documented in [GitHub workflow status](docs/project/GITHUB_WORKFLOW_STATUS.md); do not bypass mandatory review or merge gates.
