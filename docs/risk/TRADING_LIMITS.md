# Trading limits

Phase 1 effective permission is zero financial actions: no order submission, real funds transfer, withdrawal, leverage, derivatives or mode activation. This is an architectural boundary, not a configurable notional threshold.

Future proposed limit dimensions: maximum order notional/quantity, daily loss, drawdown, per-venue and per-asset exposure, outstanding orders, unmatched legs, inventory minimums, price deviation and stale-data age. Values are intentionally unspecified until a separately authorized risk model and account context exist.

Limits must be enforced centrally before submission and under concurrency, survive restart, fail closed on unknown balances/fees/prices, and produce auditable rejections. Hard-limit changes require explicit owner approval plus independent quantitative/QA/security review.
