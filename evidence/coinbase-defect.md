Requirement: P1-ADAPTER, P1-EXCHANGE, P1-BOOK.

Business objective: sustain public Coinbase level2 connectivity without false gap recovery or lost book continuity.

Observed trigger: a45-second real-public engine diagnostic recorded8 Coinbase AdapterError reconnects. Sanitized envelopes showed l2_data sequences0(snapshot),1,2, then subscriptions acknowledgements3,4, followed by l2_data5. The adapter validated only level2 messages, falsely treating sequence5 as a missing-frame gap.

Acceptance: validate continuity across every websocket envelope, while linking normalized BookEvent.previous_sequence to the prior accepted book event. Real dropped-message gaps must still fail closed. Add deterministic exact-envelope regression and confirm extended bounded public snapshot/delta reconstruction without this false failure.

Dependencies: initial adapter contract and core book validation. Assigned role: Exchange Integration; independent reviewer: native core reviewer who did not author adapter.

Testing: adapter contract suite, complete deterministic suite/coverage, true-gap negative test,45-second public-only diagnostic, independent affected-scope review and CI.

Security: public data only; no authenticated endpoints, keys or orders. Preserve invalidation/recovery gates. No suppressed test or weakened continuity assertion.

Definition of done: regression and true-gap tests pass, public evidence captures corrected behavior, independent review approves affected source, PR CI passes, traceability and handoff updated. Original failure evidence retained.
