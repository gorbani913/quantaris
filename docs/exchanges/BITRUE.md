# Bitrue

Classification: **Restricted for this United States/California deployment**. Official source review: 2026-12-01. The product owner's account ownership does not override contractual eligibility.

[Bitrue Terms of Use](https://support.bitrue.com/hc/en-001/articles/4405473110681-Bitrue-Terms-of-Use), section 6, lists the United States among excluded jurisdictions. Consequently BitrueAdapter rejects discovery and streaming before opening any network connection. There is no environment switch to bypass this restriction. No live Bitrue connectivity test is performed from this deployment. Re-evaluation requires official clarification of eligibility and owner authorization where scope changes.

[Official spot API documentation](https://www.bitrue.com/api_docs_includes_file/spot/index.html) was read for offline integration research. It documents `/api/v1/exchangeInfo`, `/api/v1/depth`, public market socket `wss://ws.bitrue.com/market/ws`, gzip frames and application ping/pong. The `market_<symbol>_simple_depth_step0` payload uses tick.buys and tick.asks. A synthetic parser maps this documented simple-depth payload to snapshots; no incremental continuity/checksum guarantee is invented. Private user stream host is distinct and is not used.

Implemented and tested: fail-closed adapter restriction and offline synthetic depth parsing. Deferred/blocked: all network market data and all private/account/trading functionality. The Phase 1 directive permits documenting the precise limitation and continuing eligible integrations.
