# Crypto.com Exchange integration specification

Status: proposed only; classification pending verification. Official sources reviewed 2026-12-01: [Exchange v1 WebSocket specification](https://exchange-developer.crypto.com/exchange/v1/docs/api/websocket-single-page/) and [official market API update](https://crypto.com/document/exchange-market-api-update-318).

Requirement EX-007: verify US/California eligibility specifically for Crypto.com Exchange (not consumer App availability) and permitted public data use before connection. For eligible deployment, plan public market socket `wss://stream.crypto.com/exchange/v1/market`, instrument discovery and `book.<instrument>.<depth>` SNAPSHOT_AND_UPDATE. Preserve exact strings; source timestamps are milliseconds. Full snapshots may replace deltas. Each update pu must equal last u; on mismatch invalidate and resubscribe for full snapshot. Respond to documented heartbeat method and treat empty delta as heartbeat according to protocol.

Done requires mocked snapshot/u/pu tests, duplicate/gap/replacement recovery, status and precision metadata, public live probe evidence and honest dashboard restrictions. No derivatives are authorized even though official examples include perpetual products. No account data or credentials are implemented.
