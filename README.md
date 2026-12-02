# Quantaris

A local, read-only cryptocurrency market-data platform preparing for later arbitrage research. Phase 1 integrates Coinbase Advanced Trade, Binance.US, Kraken, Gemini and Bitstamp public spot APIs. Bitrue remains restricted. No exchange credentials, order execution, transfers, balances or profit claims are implemented.

**MARKET_DATA_ONLY is the only accepted operating mode. Phase 2 and live trading require explicit owner authorization.**

The platform discovers full spot catalogs, separates canonical asset/quote identities, identifies verified overlaps and limits subscriptions to a configurable relevant subset (default three markets per venue). Unknown tickers never join across venues; USD, USDT and USDC are distinct. Public venue volumes and explicitly labeled same-pair monitoring references are separate. Account-specific fees and transfer-network compatibility remain unverified.

Install on Python 3.13 (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
.\.venv\Scripts\python.exe -m scripts.install_hooks
.\.venv\Scripts\python.exe -m quantaris
```

Use the URL printed by the launcher. On this workstation port 8000 belongs to the unrelated `maestro-ai-ai-agents-1` Docker service; Quantaris uses **http://127.0.0.1:8001/**. The launcher reserves a free loopback port without stopping other applications. `--port 8001 --strict-port` requires exactly that free port; `--fixture` selects clearly labeled synthetic input. Do not launch multiple instances against the same history database. First full Gemini discovery intentionally takes about three minutes to respect public request limits. Stop a foreground service with Ctrl+C.

`.env.example` lists validated environment settings. Files named `.env` are not loaded automatically. Configure `QUANTARIS_MARKETS_PER_EXCHANGE`, `QUANTARIS_QUOTES`, volume/minimum metadata filters, retention, history byte budget and disk threshold before startup. Subscription choices are monitoring policy, not executable arbitrage opportunities or capital allocations.

Local verification:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov --cov-report=term-missing
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m mypy
.\.venv\Scripts\python.exe -m bandit -r src -ll
.\.venv\Scripts\python.exe -m pip_audit -r requirements.lock
.\.venv\Scripts\python.exe scripts/validate_docs.py
.\.venv\Scripts\python.exe scripts/benchmark_pipeline.py
```

The full local gate is `python -m scripts.quality_gate --gitleaks <verified-scanner-path>`. The installed pre-push hook rejects main, deletion and non-fast-forward updates; full local checks on every push are opt-in with `QUANTARIS_PRE_PUSH_QUALITY=1`. CI requires all quality/security/browser jobs. Local hooks are bypassable and are not server branch protection. Stay GitHub Free/private. The [controlled merge policy](docs/project/MERGE_POLICY_PROPOSAL.md) remains a draft requiring owner approval; no automatic merge is authorized.

API: `/healthz`, `/api/v1/status`, `/api/v1/catalog`, `/api/v1/markets`, bounded cursor-based `/api/v1/events`, historical `/api/v1/replay`, `/metrics`, `/openapi.json`. Cached API views and history reads do not execute on the receive loop. Prices/quantities remain exact strings. Historical replay is always labeled historical/stale and is never substituted for a live snapshot.

Back up without overwriting existing files:

```powershell
.\.venv\Scripts\python.exe scripts/history.py backup data/market.sqlite3 data/backup.sqlite3
.\.venv\Scripts\python.exe scripts/history.py restore data/backup.sqlite3 data/restored.sqlite3
.\.venv\Scripts\python.exe scripts/history.py replay data/restored.sqlite3 coinbase BTC-USD
```

History is bounded by retention, queue and disk budgets. Capacity exhaustion fails closed; retention deletes do not guarantee physical SQLite compaction. Follow [backup/recovery procedures](docs/operations/BACKUP_RESTORE.md) before rotating or compacting a database. Measured offered workloads are not production throughput promises; public API latency is not execution latency.

Start any Codex, Claude Code or human session at [AGENTS.md](AGENTS.md), [PROJECT_STATUS.md](PROJECT_STATUS.md), [HANDOFF.md](HANDOFF.md) and the [Phase 1 acceptance report](docs/project/PHASE1_ACCEPTANCE.md). Original and continuation directives, real independent reviews, raw verification summaries and known limitations are in the repository. No proprietary conversation memory is required.
