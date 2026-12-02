# Execution model

Status: future design only; there is no Phase 1 execution path.

A future strategy emits an intent rather than calling exchange order APIs directly. Risk validates mode, authorization, exposure, inventory, freshness and limits before an execution service handles idempotent order lifecycle, fills, cancellation and reconciliation. Each leg has explicit pending/accepted/partial/filled/cancelled/rejected/unknown states.

Multi-leg actions are not atomic across exchanges. Unmatched exposure, timeout ambiguity, duplicate submission and restart recovery require durable intents, idempotency keys and reconciliation before retries. Do not promise hedging or guaranteed unwind liquidity.

Owner authorization, separate financial acceptance, independent quantitative/QA/security review and verified exchange eligibility precede any implementation that can submit real orders.
