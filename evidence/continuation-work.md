Requirement: P1-CONT, P1-COVERAGE, P1-CATALOG, P1-STORAGE, P1-FREE-GOV.

Business objective: prepare reliable, economically relevant public spot coverage for future arbitrage analysis with approximately $1,000 personal capital. This work remains Phase 1 and makes no profitability claim.

Scope: preserve the verified foundation; implement at least five eligible public exchanges, dynamic overlapping markets and bounded subscriptions, explicit asset/quote identities, public retail fee/metadata research, isolated batched persistence with bounded backpressure and reconstructable replay, disk safety/backup/recovery, representative load measurements, enhanced local dashboard and safe port-conflict startup, GitHub Free compensating hooks and fail-closed PR/merge validation.

Acceptance: actual per-exchange discovery/books/protocol/eligibility evidence; no restricted networking; deterministic boundary/failure/recovery/security tests; core line coverage at least 85%; independent source reviews; clean local and current-head CI gates; measured workload/extended public reliability reports with actual duration and limits; forty-condition acceptance report and complete portable handoff. Actual fees versus conservative public assumptions are distinguished. USD, USDT and USDC remain separate. No order or Phase 2 implementation.

Dependencies: verified baseline 3a1136a and open PR #11. Assigned roles: root backend/data/architecture; exchange_adapters integration; dashboard frontend; architecture_docs GitHub governance/security; cross-role independent reviews.

Security: public APIs only, no keys/orders/transfers, loopback only, no unrelated service termination. Remain GitHub Free/private. No direct main pushes, forced history, fabricated approvals or automatic merge. Proposed controlled merge policy must be presented for explicit owner approval after controls are verified.

Testing: existing 70-test baseline plus venue-specific protocols, normalization, overlap/selection, queue/storage failures/disk exhaustion, restart replay/retention anchors, concurrent API/load tests, browser catalog/fees/freshness, formatting/mypy/lint/security, staged/history secrets and actual hosted CI. CI stays deterministic and free-plan conscious.

Definition of done: implementation tested and independently reviewed, findings remediated, evidence/current source revisions linked in the PR and repository, no hidden deferred mandatory work. Explicitly distinguish any genuine block or deferred future-phase feature.
