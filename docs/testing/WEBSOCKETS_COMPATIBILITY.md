# WebSockets17.4 dependency compatibility

Author/execution owner: native `/root/exchange_adapters`,2026-12-02 UTC (2026-12-01 America/Los_Angeles). Work package: [issue21](https://github.com/gorbani913/quantaris/issues/21), [Dependabot PR18](https://github.com/gorbani913/quantaris/pull/18), branch `feature/18-websockets-maintenance`. These are authored implementation/test results, not independent approval or a merge decision. The owner authorized controlled dependency maintenance only; no Phase2/private API/orders/keys or production activation is introduced.

## Official source and compatibility assessment

The [official PyPI17.4 release](https://pypi.org/project/websockets/17.4/) and [tagged upstream changelog](https://github.com/python-websockets/websockets/blob/17.4/docs/project/changelog.rst) identify17.4, released2026-10-30, as the current stable17.x candidate. It requires Python>=3.11; this execution used Windows CPython **3.13.3**. PyPI license expression is **BSD-3-Clause**. Actual CPython313Windows-amd64 wheel download was219560bytes and its SHA256 matched official PyPI metadata: `203e42eb77e06f85778a908b34c5ad032f34e98a68ef33920d6685c1e65a9420`. The exact artifact metadata is retained in [machine-readable evidence](WEBSOCKETS_COMPATIBILITY.json).

[Official17.x changes](https://websockets.readthedocs.io/en/stable/project/changelog.html):17.0 raises the Python minimum, removes long-deprecated module aliases, makes selected boolean arguments keyword-only and changes some handshake header/synchronous API behavior.17.2 changes exceptional asynchronous context exit to close1011.17.3 fixes a receive-cancellation/fragmentation race.17.4 bounds fragmented-message frame count to mitigate memory exhaustion; its changelog's CVE identifier was pending, so no identifier is invented here. A clean advisory database result does not erase this upstream security notice. The versioned source was downloaded and inspected rather than trusting an occasionally stale documentation header.

All five adapters explicitly import the supported [asyncio client connect API](https://websockets.readthedocs.io/en/stable/reference/asyncio/client.html), pass supported keyword timeout/keepalive/queue/message-size controls, call send with one message and use recv or asynchronous iteration inside a context manager. They do not call removed aliases or affected positional boolean/synchronous APIs. They leave retry/backoff to the application rather than using library automatic reconnect. No adapter code repair was indicated by source inspection or the executed tests. A tested actual17.4 lock is required; merely relaxing the upper range while retaining16.1.1 would not verify17.x. A minimum17.4 requirement is recommended to exclude releases before the upstream fragment-limit fix; final dependency metadata/lock is the Orchestrator's separate change.

## Real-library offline transport matrix

The new [test suite](../../tests/test_websockets_real_transport.py) uses actual `websockets.asyncio.server.serve` bound to an ephemeral127.0.0.1port and actual client connections. Only the venue URI is redirected; the socket implementation is not faked. Binance REST snapshot is deterministic HTTP MockTransport. No exchange network, secrets, database or running application is involved. Production keepalive/size/queue kwargs are asserted before documented intervals are accelerated for bounded testing.

| Actual installed library | Same eight synthetic real-transport cases | Actual pytest result |
| --- | --- | --- |
|16.1.1 baseline | Five venue cases plus normal/cancelled receive, fragmentation security boundary and cancellation during a fragmented message |8 passed in1.07s |
|17.4 isolated candidate | Identical cases |8 passed in1.09s |
|17.4 integrated tracked suite | Same implementation copied into tests/ |8 passed in1.36s |

Each venue case asserts its actual subscribe frames/native path, fragmented JSON snapshot and delta, core exact reconstruction to the expected quantity, real server ping/client pong and client keepalive latency, abnormal1011server close, explicit invalidation and a new connection beginning with an authoritative snapshot, then cancellation of pending receive and complete close/handler cleanup. Exceptional cancellation close is checked as1000for16.1.1 and1011for17.4, reflecting the upstream behavior change. The application owns retry scheduling; this test checks the transport and fresh stream invocation rather than pretending the adapter contains backoff.

The two receive cases verify that cancelling pending recv does not lose the next complete message, including cancellation after the first fragment before its continuation. The tiny bounded security case sends4097one-byte fragments with an8KiB message ceiling:16.1.1 accepts the4097-byte message, while17.4 rejects with1009. This is a safe small demonstration of the new frame-count defense, not an attempted memory-exhaustion benchmark. Ruff format/lint passed for both new source files. The root complete suite, independent review and actual latest-head hosted checks remain separate mandatory gates.

## Actual stateless public verification

Executed using the isolated17.4 environment:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
evidence/local/dependency-websockets/venv/Scripts/python.exe scripts/probe_websockets_compatibility.py --run-public --timeout 40 --output docs/testing/WEBSOCKETS_COMPATIBILITY.json
```

**All five venues and all ten sessions passed.** Every session observed an authoritative BTC-USD snapshot, a subsequent delta and a valid reconstructed exact-decimal book. The client then deliberately closed that stream and opened a fresh connection requiring its own snapshot and delta. Source before/after fingerprints were equal (`source_changed_during_run=false`). Bitrue and private endpoints were never attempted. The probe skips broad discovery and does not instantiate Engine, access a database, touch the production service or its processes, or alter the main virtual environment.

| Venue | Session1 elapsed seconds | Fresh session2 elapsed seconds | Result |
| --- | --- | --- | --- |
| Coinbase |2.7123|1.9243|Snapshot+delta/reconstruction twice; first full snapshot12484bids/25825asks |
| Binance.US |10.3426|8.9695|REST snapshot/diff bridge and valid updates twice |
| Kraken |1.5610|1.0167|100levels/side CRC-validated snapshot and delta twice |
| Gemini |1.9284|2.5010|Current depth protocol snapshot and delta twice |
| Bitstamp |1.6909|1.7810|Same-socket snapshot/diff anchor twice; multiple snapshots permitted |

Elapsed session time includes connection, waiting for messages, core application and closing; it is not handshake-only, one-way network or execution latency. Sessions had a40second budget each; none timed out. Total process duration was not separately instrumented. This verifies client-initiated resubscription, not an observed spontaneous outage/backoff recovery, a soak or a long-run availability SLO. Full event payloads were not written to the artifact. Source/local clocks remain uncalibrated. Public connectivity does not establish private account or California trading eligibility.

## Security and remaining gates

Actual isolated `pip_audit` against a scratch copy of the full baseline lock with only WebSockets replaced by17.4 returned exit0 and **no known vulnerabilities**; advisory date is this execution. PyPI metadata/wheel hash were separately checked. Initial isolated pip check appropriately refused while old project metadata still declared `<17`; that pre-PR18 failure was not reported as successful dependency consistency. The Orchestrator updates the real lock/project metadata and reruns installed package consistency, complete tests, scanning and hosted CI for the actual final revision.

The running old public service's near5GiB history capacity is a preexisting separate operational risk. This stateless probe makes no storage-health claim and neither rotates nor overwrites that database. Integration adds tests and an explicitly opt-in manual probe only; deterministic CI does not call public exchanges. Independent reviewer approval, current-head remote CI/security and controlled merge validation are still required before any authorized PR18 merge.
