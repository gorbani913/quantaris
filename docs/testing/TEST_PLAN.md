# Test plan

1. Install from locked manifests in an isolated environment; record Python/package versions.
2. Run ruff and source security checks; validate docs, action pins and contracts.
3. Run pytest with coverage; inspect uncovered implemented core branches and preserve >=85% requirement.
4. Exercise finite/invalid decimal input, snapshots/deltas/deletes, duplicates, sequence gaps/out-of-order, stale timestamps and invalid recovery.
5. Exercise Coinbase/Binance.US normalization and protocol failures with mocked HTTP/WebSocket; prove restricted Bitrue makes no network call.
6. Exercise collector disconnect/reconnect/cancel, API read-only/mode/host checks, persistence reopen/retention and bounded replay.
7. Smoke-test same-origin dashboard under explicitly labeled fixture mode, then verify available live public states separately.
8. Run repeatable processing benchmark and optional public probe; report sample/clock/hardware/source limits.
9. Obtain independent review, remediate, rerun affected checks and record actual acceptance.

Commands and run URLs belong in TEST_RESULTS.md. Missing tooling, permission or regional access is a blocker with evidence, not a passing result.
