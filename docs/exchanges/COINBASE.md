# Coinbase Advanced Trade

Classification: public market data only. Official source review 2026-12-01; no account verification or trading permission is inferred.

- [List public products](https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/rest-api/public/list-public-products): unauthenticated GET `https://api.coinbase.com/api/v3/brokerage/market/products`; offset/limit spot discovery, base/quote identifiers and increments.
- [Advanced WebSocket endpoints](https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/websocket/websocket-endpoints): public `wss://advanced-trade-ws.coinbase.com`, JWT not required; heartbeat subscription maintains idle channels.
- [Level2 schema](https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/websocket/level2): subscription `level2`, inbound `l2_data`; snapshot then absolute new_quantity updates, zero removes a level.
- [Coinbase licenses/disclosures](https://www.coinbase.com/legal/licenses?locale=en): California consumer disclosures exist; this source is not an approval of this user's account, automated use, each asset, or future commercial distribution. Recheck current terms/licensing before private functionality.

Implemented: public spot market discovery, validated normalized identifiers, exact increment strings, one-market level2 socket, heartbeats, source timestamp conversion, connection-wide envelope continuity and duplicate rejection. Subscription acknowledgements and heartbeats consume sequence slots and are checked before channel filtering; normalized previous_sequence references the prior accepted market event. Unexpected products/sides/types and genuine missing-envelope gaps fail closed. No exchange checksum is claimed. Reconnect obtains a fresh server snapshot. Metadata pagination is bounded; exhaustion is an explicit error. REST and socket opening durations are transport measurements, never order latency.

Verification: synthetic fixtures and deterministic mocks are in tests/test_adapters.py. Bounded public probe evidence belongs in CONNECTIVITY_RESULTS.json. Reachable REST alone does not verify the websocket. Limitations: no private products, account data, fee schedules or orders; long-lived soak and full market coverage remain separate acceptance work.
