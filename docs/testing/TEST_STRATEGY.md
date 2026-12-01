# Test strategy

Use deterministic fixtures, fake clocks and mocked transports for CI. Separate live public probes from reproducible tests. Test invariants and failure effects rather than mirroring implementation. Core financial/domain logic line coverage target is at least 85%; percentages do not replace adversarial behavior tests.

Layers: exact value/unit/property tests; atomic order-book snapshot/delta/sequence tests; venue contract/protocol fixtures; collector lifecycle/cancellation/reconnect/stale tests; SQLite reopen/retention/replay; API contract/configuration/security negatives; dashboard smoke/browser interaction; repeatable processing benchmark.

Independently inspect exchange sequence rules and fixture provenance. Synthetic fixtures must be labeled. No test uses private credentials, places orders or depends on an exchange being reachable. Live probe evidence records timestamp, endpoint, outcome and limitations.

Actual QA and review identify process and revision. Review the 30 master acceptance conditions and report blocked/unverified separately. TEST_RESULTS.md is owned by the verification role and contains executed outcomes.
