# Read-only API contract

The executable contract is /openapi.json and src/quantaris/schemas.py. Bind to loopback only. The launcher prints the actual port; on this workstation Quantaris uses http://127.0.0.1:8001 because unrelated Docker software occupies8000.

| Route | Meaning and limits |
| --- | --- |
| GET / | Packaged dashboard, same-origin static assets |
| GET /healthz | application=quantaris, MARKET_DATA_ONLY, live_trading_enabled=false; API health does not certify venues |
| GET /api/v1/status | Cached top20 book views, venue state, timing distributions, bounded ingress/writer queues and resource counters |
| GET /api/v1/markets | All discovered markets, active membership, asset-verification and available precision/minimum fields |
| GET /api/v1/catalog | Full discovery, canonical overlaps, selection criteria, conservative public fee research and its limitations |
| GET /api/v1/events | Persisted events, since_ms>=0, after_id>=0, limit1..10000; response bounded32MiB; lifetime cursor survives pruning |
| GET /api/v1/replay | Historical reconstruction for validated exchange/symbol and optional at_ms;404 if no retained valid snapshot |
| GET /metrics | Public message/error/reconnect counters and live-trading-disabled gauge |

Financial amounts are fixed decimal strings; unknown volumes, minimums and fees remain null. Source timestamps and local UTC receive timestamps are separate. Duration metrics use monotonic time. Public-source clock skew prevents interpreting source-minus-receive differences as execution latency.

Book valid, stale and durable are independent. Queued accepted frames are volatile until SQLite commit. API views do not promise every top20 view has committed; durable is tied to its published token. Reconstructed history is explicitly historical and cannot establish live freshness.

Catalog identities are verified per venue. USD, USDT and USDC remain separate; unmapped and wrapped claims are quarantined from canonical overlap. Monitoring reference volumes identify their source venues and same base/quote scope; they do not fill unknown local volume or prove executable liquidity. Discovery is broader than bounded subscriptions.

Large catalog serialization and history reads run outside networking. Responses carry CSP, anti-framing, no-store and MIME protections. No account, order, transfer, withdrawal, strategy, profit or trading-mode mutation route exists. See [backup/replay](../operations/BACKUP_RESTORE.md) for storage limits.
