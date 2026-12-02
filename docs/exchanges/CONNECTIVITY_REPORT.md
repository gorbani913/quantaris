# Public connectivity verification — 2026-12-01

Native process: `/root/exchange_adapters`. This process authored the adapters; it is not an independent code-review approval. It independently exercised the domain implementation authored by `/root`. All requests used public spot endpoints, without account credentials, order methods or geographic workarounds.

Commands:

```powershell
.venv/Scripts/python.exe -m pytest tests/test_adapters.py -q
.venv/Scripts/python.exe -m ruff check src/quantaris/adapters tests/test_adapters.py scripts/probe_exchanges.py
.venv/Scripts/python.exe scripts/probe_exchanges.py --timeout 25
```

Deterministic adapter suite: 20 passed; initial verification 1.60 seconds, repeated after remediation 0.85 seconds. Ruff initially found B023 in a test lambda over a loop variable. Binding the current response explicitly fixed it; Ruff then passed. Later project-wide config edits briefly introduced a duplicate pytest setting; this was reported to the owning Orchestrator rather than silently editing another role's file.

Default sandbox network attempts returned ConnectError for Coinbase and Binance.US. The same bounded probe with authorized network access connected to their documented official endpoints. This is an execution-sandbox permission difference, not an exchange geographic bypass. Bitrue was rejected by local jurisdiction policy before network access in every run.

An initial transport/parser probe verified Coinbase discovery (903 spot markets), BTC-USD snapshot/deltas, and Binance.US discovery (629 markets), BTC-USDT snapshot/deltas. Transport success did not establish complete application reconstruction. Strengthening the probe to apply each event through the core `OrderBook` exposed a real integration defect: Coinbase's snapshot had 12, 639 bid entries and 25, 742 ask entries, exceeding the core's initial 10, 000 levels-per-side budget. The result was correctly `BookError: oversized update`; Coinbase was not claimed domain-verified. The defect was reported to `/root` for a bounded capacity correction and regression test, without truncating authoritative full depth.

Binance.US snapshot and incremental application passed actual core validation: one observed book contained 397 bids and 1, 239 asks after updates. The selected BTC-USDT symbol retains its true quote asset and must never be presented as USD. Three observed events verify a short session only; no soak reliability or execution latency claim follows.

Remediation independently rechecked: the Orchestrator raised the explicit core capacity to 100, 000 levels per side. The next bounded probe applied a Coinbase snapshot with 12, 697 bids/25, 685 asks and subsequent deltas successfully; final book validity was true. Its three measured domain-apply samples ranged from 4.23 to 130.36 ms (the maximum includes initial full snapshot construction); latest delta was 18.09 ms. Binance.US also passed core validation, with 402 bids/1, 239 asks in its snapshot, and domain-apply samples 0.151–5.804 ms. This measured full-depth cost is relevant to future optimization and is not represented as a low-latency execution benchmark. Latest repeated deterministic verification: 20 adapter tests passed in 1.20 seconds; scoped Ruff checks passed.

The latest authoritative machine-readable probe output is `CONNECTIVITY_RESULTS.json`. It records the exact timestamp, discovered market count, selected normalized metadata, received/applied events, snapshot depth counts, valid book state, transport durations, domain-application timings and failure classifications. Treat a failed latest probe as unresolved until a later verified rerun is recorded. Socket opening time and REST round-trip time are measured transport durations; domain apply duration excludes exchange latency and persistence. No order execution latency was measured.

Further integrated verification exposed issue #12: Coinbase control envelopes consume shared connection sequence numbers. Actual observed sequence was market 0, 1, 2; subscription acknowledgements 3, 4; market 5. Checking only market messages produced false gaps after a short initial successful probe. The fix validates all envelopes before filtering, while normalized previous_sequence links the prior market update. Real missing envelopes still fail closed. Regression suite now has 22 adapter tests; full suite has 70 passing tests. Independent /root/dashboard reviewed the correction.

Post-fix integrated Engine soak: 45.06 seconds, Coinbase 702 messages and Binance.US 132 messages; both zero errors/reconnects and valid/fresh books at completion. Original failed soak is PUBLIC_SOAK_BEFORE_FIX.json and corrected result PUBLIC_SOAK_RESULTS.json under docs/testing. Root also reran public dashboard verification: both rows FRESH and no console errors. These bounded observations do not establish long-run reliability.
