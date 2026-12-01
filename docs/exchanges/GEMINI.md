# Gemini integration specification

Status: proposed only; deployment classification pending verification. Official sources reviewed 2026-12-01: [current stream reference](https://developer.gemini.com/websocket/streams), [REST market data](https://developer.gemini.com/rest/market-data), [archived v2 page](https://developer.gemini.com/websocket/archived/v2).

Do not build against an archived v2 feed merely because older examples use it. Resolve the current core spot depth protocol, discovery metadata, sequence scope, timestamp unit (current bookTicker describes nanosecond E) and authoritative snapshot/recovery contract first. Public bookTicker provides top-of-book and cannot establish full-depth reconstruction. Preserve exact decimal strings and metadata-derived symbols.

Requirement EX-005: Exchange Integration owns implementation after official US/California access review and initial framework stabilization. QA must test wire-level sequence gaps, reconnect snapshots, timestamp normalization, duplicates and changing status. Independent public connectivity evidence must distinguish ticker from full depth. Account/order streams and credentials are out of scope.
