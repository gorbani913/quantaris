# Kraken integration specification

Status: proposed, not implemented or connectivity verified. Deployment classification: pending verification. Official protocol sources reviewed 2026-12-01: [v2 book](https://docs-legacy.kraken.com/api/docs/websocket-v2/book/) and [official WebSocket FAQ](https://support.kraken.com/articles/360022326871-kraken-websocket-api-frequently-asked-questions).

Proposed work: use official instrument metadata for BASE-QUOTE and price/quantity increments; subscribe public spot `wss://ws.kraken.com/v2` book with snapshot. Parse numeric JSON lexemes directly to decimal (no intermediate float). Apply each update batch, truncate to subscribed depth and verify documented CRC32 top-ten checksum, preserving protocol formatting. Reject checksum mismatch and resubscribe for snapshot. Add tests for sequential updates to same price, zero deletes, exact decimal JSON and checksum serialization.

Dependencies: stable initial adapters and US/California terms/asset review before enabling access. Requirement EX-004, assigned Exchange Integration with Quant/QA/Security reviews. Done requires deterministic contract tests, bounded public probe evidence, checksum failure recovery and dashboard truthful status. No credentials or account endpoints are necessary or authorized.
