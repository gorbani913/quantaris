# ADR 0002 — Exact public data and absent execution

Date: 2026-12-01. Status: selected Phase 1 safety contract.

Parse price, quantity, tick and lot values from text into finite Decimal values. Reject NaN, infinity, negative quantities and nonpositive prices. Preserve decimal text across JSON and SQLite; do not round prices through JavaScript Number. Units and timestamps are separate from money.

Only MARKET_DATA_ONLY may start. PAPER_TRADING and LIVE_TRADING are reserved future names and must fail startup in Phase 1. No private credentials or order/transfer/withdrawal transport may be implemented. A disabled UI button is insufficient: there must be no executable financial path.

Book validity is distinct from connectivity. Apply event batches atomically. Duplicate/gap/out-of-order handling follows each exchange protocol. Invalidate unsynchronized output and recover from an authoritative snapshot. Restarted stored books remain historical until fresh synchronization. Source time, receive UTC time and monotonic duration have different semantics.

Future trading, financial methodology and hard limits need separate authorized acceptance and quantitative/QA/security review.
