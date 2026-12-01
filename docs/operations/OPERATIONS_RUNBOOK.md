# Operations runbook

Scope: local Phase 1 public market data. Read README and LOCAL_DEVELOPMENT.md for locked install commands. Run .venv/Scripts/python -m quantaris; service binds to 127.0.0.1:8000. No exchange keys are needed. QUANTARIS_SOURCE=fixture is explicitly synthetic/offline.

Check /healthz then /api/v1/status and /. Verify mode is MARKET_DATA_ONLY, live_trading_enabled is false, venue statuses reflect actual connectivity/restrictions, and books show synchronization/freshness. /metrics exposes operational counters; /api/v1/events is bounded persisted-event retrieval, not a strategy backtest.

If a venue fails, inspect sanitized error/category, freshness and reconnect count. Do not treat stale/cached books as live. Bitrue is restricted for US and must not be retried through alternate routes/proxies. Do not bypass remote restrictions.

Stop with Ctrl+C. Verify collectors/sockets/database close and port is released. Back up only through consistent SQLite backup or stopped service. Startup/shutdown validation and real probe outcomes must be recorded, not inferred from these instructions.
