# Bitstamp integration specification

Status: proposed, not implemented or connectivity tested. Classification: pending verification. Official source reviewed 2026-12-01: [Bitstamp REST API](https://www.bitstamp.net/api/) including GET `/api/v2/order_book/{market_symbol}/`; [WebSocket reference](https://www.bitstamp.net/websocket/v2/) is an additional implementation prerequisite.

Requirement EX-006: verify current US/California and market-data redistribution terms; discover supported spot markets/precision, then select public snapshot channel or document a provable REST-to-diff bridge. Do not assume microtimestamps guarantee consecutive gap detection. Do not use authenticated historical account event endpoints as public market recovery. Normalize wire prices from decimal strings.

Done requires authoritative initial depth, reconnect recovery, explicit sequence/checksum limitations, synthetic protocol fixtures and independently verified bounded public stream. Tests must cover incomplete snapshots, stale timestamps, malformed subscription replies, duplicates and server reconnect commands. Additional infrastructure is unnecessary; use existing adapter boundary.
