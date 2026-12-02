# Deterministic exchange fixtures

`coinbase_level2.json` is synthetic protocol-shaped test data, not a captured exchange feed and not a market price observation. It is derived from the official Coinbase Advanced Trade level2 contract, verified 2026-12-01: https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/websocket/level2 . Additional payloads in `test_adapters.py` are likewise synthetic. Tests must not infer live exchange connectivity from fixture success.
