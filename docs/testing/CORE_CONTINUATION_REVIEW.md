# Independent core continuation review

Reviewer: native process `/root/architecture_docs`, independently reviewing runtime/persistence/catalog/assets/API/config/domain source authored by `/root`. Date: 2026-12-01. This reviewer did not author those implementation files. This report does not review or approve the reviewer's newly authored governance controls; another process must review those. No formal GitHub approval is claimed.

Status: initial changes were requested; all blocking findings were corrected and affected scope was re-reviewed. The final decision below applies only to the identified source snapshot. The prior committed foundation is `3a1136a`; new continuation source is initially uncommitted. Final source hashes/revision and remediation outcomes must be appended after affected re-review/global formatting. Findings identify symbols rather than unstable pre-format line numbers.

## Findings

| ID | Severity | Source / trigger / consequence | Required correction / initial verification |
| --- | --- | --- | --- |
| CORE-01 | High, blocking | persistence.BatchWriter.close joins without checking pending/error; worker returns on stop during failed append. Accepted history can remain unpersisted while shutdown reports success | Surface undrained/error state and clean remaining resources in finally. Independently reproduced failed append: close returned normally with queue_depth=1, events_written=0, error=OSError |
| CORE-02 | Medium, blocking | assets.identify accepts any normalized name when a native alias exists. identify(kraken,XBT,ETH) returns verified Bitcoin despite contradictory ETH metadata | Require normalized identity to match the explicit alias target; contradiction must be unverified/rejected. Independently reproduced verified=True |
| CORE-03 | Medium, blocking | persistence.reconstruct discards schema_version when filtering BookEvent fields | Explicitly validate supported payload versions, handle absent legacy version deliberately, reject unknown. Independently appended payload version999 and reconstructed valid=True |
| CORE-04 | High, blocking | runtime subscription retirement invalidates but retains complete full-depth books and associated maps forever | Bound retirement state: release full depth and related per-stream maps or retain a documented bounded tombstone/LRU. Active subscription count alone does not bound cumulative memory/status growth |
| CORE-05 | Medium, blocking | persistence.reconstruct holds store-wide writer RLock across historical cursor and CPU book reconstruction; backup holds it across whole copy | Isolate file-backed read/backup connections under WAL and bound historical work. Independently paused historical apply: concurrent append could not complete during100ms pause, then completed after release. This is a controlled contention reproduction, not a production benchmark |
| CORE-06 | Medium, blocking | concurrent collect/subscription tasks call _refresh_catalog; each captures different market snapshot then offloads build. Older slower completion can overwrite newer catalog | Serialize or generation-check publication, with deterministic overlapping-build regression test; prevent unnecessary subscription churn |
| CORE-07 | Medium, blocking | Engine.close adapter loop precedes writer/store cleanup, so one adapter.close exception skips remaining cleanup. Ingress drain deadline also risks unresolved already-dequeued futures | Close all resources and settle accepted futures; aggregate/report failures after cleanup. Verify graceful/error/deadline paths with owned worker lifecycle |
| CORE-08 | Medium, blocking | replay fetchall bounds rows but not bytes; large complete checkpoints can make one10000-row response materialize GBs of history | Bound serialized bytes and paginate/reject oversize; bound reconstruction work/duration. Do not call row-count-only limits memory-safe |
| CORE-09 | Medium, blocking | event-driven100ms view throttle never publishes a final delta when the stream then becomes quiet | Periodically flush dirty views on the ordered executor; independently reproduced domain bid100.5 while API bid remained100 beyond150ms without another event |
| CORE-10 | Medium, blocking | optional exchange_time_ms accepts NaN/bool/wrong type; invalid timestamp can persist with valid book and later fail API BookView contract | Validate optional timestamp type/range before book mutation. Independently injected NaN: accepted valid=True, followed by Pydantic ValidationError |
| CORE-11 | Medium, blocking | stream.aclose exception escapes finally, killing collector while its completed task stays in subscriptions and is not restarted | Isolate/sanitize close failures, preserve cancellation and supervise completed tasks. Independently reproduced disconnect+aclose OSError and completed task retained as active; AsyncIterator may also have no aclose |

## Additional observations needing verification

- API /markets returns a response_model from an async handler after to_thread. FastAPI response validation/serialization can still run on the receive loop for a large catalog. Measure and move substantial serialization off-thread; a to_thread data lookup alone does not demonstrate full request isolation.
- Health handler returns application=quantaris but the Health response model lacks the field, so it is stripped; preserve the marker if using it to distinguish the owned service from unrelated local listeners.
- Backup/restore precheck avoids ordinary overwriting but an exists-then-connect race could overwrite a concurrently created destination. Consider exclusive destination creation when strengthening concurrent maintenance behavior.

## Independently executed baseline checks

`python -m pytest tests/test_runtime.py tests/test_domain.py -q`: 45 passed in1.87s with one upstream FastAPI/Starlette HTTPX deprecation warning. These existing checks did not detect CORE-01/02/03, demonstrating need for meaningful failure regressions.

One-off isolated checks (no network/private credentials/orders) independently reproduced contradictory asset identity, unsupported event-payload reconstruction and silent failed-writer close. A file-backed temporary SQLite test paused historical OrderBook.apply and observed writer lock contention; it released/joined workers and closed storage afterward. No benchmark throughput or live exchange reliability is inferred.

## Safety/design observations

Mode remains MARKET_DATA_ONLY, no private/order transport or financial mutation route was observed, canonical USD/USDT/USDC identities remain distinct, wrapped/unknown assets default venue-local, and fees/unknown values are labeled rather than invented as zero. Domain precision uses bounded decimal text and a100-digit local calculation context for displayed depth; displayed spread/depth are explicitly not executable opportunity sizing.

Selected one-process worker architecture is reasonable for measured Phase1 workloads, but isolation/queue/lifecycle evidence must match actual source. A separate thread does not remove writer lock contention, GIL effects, unbounded retained maps or unresolved shutdown futures. No Phase1 acceptance or later-phase authorization is provided by this initial report.

## Remediation and final provenance

Author added corrections and meaningful regressions for CORE-01 through CORE-09. Independent affected runs of domain/runtime/history/catalog tests now passed67 tests in3.25s. Writer fault repetition now raises on uncommitted close; contradictory aliases reject; unsupported versions reject; paused file-backed historical reader now permits concurrent append through separate WAL connection. Retirement removes full-depth/cache maps and explicitly rejects/counts cancelled queued frames, preventing the independently reproduced resurrection race. Serialized/revision-checked catalog publication avoids stale builds. Cleanup aggregates adapter failures after closing remaining adapters, writer and store; a separately injected ingress drain deadline surfaced an ExceptionGroup, settled/cancelled the accepted queued future and stopped the writer. These are observed isolated fault results, not live-network reliability claims.

Periodic dirty-view flush and the quiet-tail regression now exercise final accepted delta publication without another exchange event. History has a32MiB serialized-record read budget,100000-event/5s cooperative reconstruction budget, cursor paging and explicit API contract errors. File-backed history/backup uses independent read-only connections; memory-only test storage retains a deliberate lock. Market/catalog API validation and JSON construction moved off-thread; health marker is preserved in the model.

CORE-10 optional exchange timestamp validation now rejects NaN/infinity/bool/negative/noninteger/out-of-int64 before publication. CORE-11 isolates stream-close exceptions, accepts valid iterators without aclose and supervises completed subscriptions. Independent one-off repeated both close-error and no-aclose recovery into a second subscription attempt without live network. Final affected focused run:75 passed in3.41s (one upstream HTTPX deprecation warning); mypy on assets/catalog/persistence/runtime passed. Fast permanent regression cases for stream-close/supervision were requested from the author. Backup destination precheck race remains a low-priority maintenance observation, not a claimed concurrent overwrite guarantee.

## Final affected-scope decision and source provenance

No remaining blocking code finding was observed in this core/runtime/persistence/catalog/assets/API/config/schema/domain scope after the described remediation and independent repetitions. Recommend acceptance of these source changes subject to final CI/scans, the actual final revision and remaining Phase1 criteria. This is not approval of this process's authored governance code, a fabricated global/GitHub account review, permission to merge or authorization for live trading/Phase2.

Author also added asynchronous history-credit backpressure: receives wait without holding a thread until bounded history capacity returns; errors still fail closed. The new regression delays writes, demonstrates a waiting producer with no silent rejection, then releases storage and reconstructs sequence3. Source and test were reviewed; existing queue/byte limits and explicit error paths remain. Published view durability binds its own token, independent of newer pending mutations.

The source snapshot below was reviewed after repository formatting on base commit `3a1136a3f81086a65d627a0ca156df3a003b3ef8`. Hashes are SHA256 of UTF-8 file bytes with CRLF normalized to LF, equivalent to this repository's .gitattributes text normalization. They are not hashes of a future unknown commit; the Orchestrator must link the final commit containing identical bytes. Changed source needs affected re-review.

| Reviewed file | Canonical LF content SHA256 |
| --- | --- |
| `src/quantaris/runtime.py` | `96ea85cc9dcf5bd6ebf71954d9e5507664b34a19b235676fda02e9e990d47c8e` |
| `src/quantaris/persistence.py` | `d3fc27aa77f2fe7f1b3a3f77f999a1ef5f761030d069594d2dd9fb4151257ae2` |
| `src/quantaris/catalog.py` | `b55f87869af6901d2520fd83993376407cd2782cdb7843a2a03c381bc797bd8f` |
| `src/quantaris/assets.py` | `3f43aa3552c2f16df2c34c294ead9a013d5f07572e96faa48632bfdba3bea3b7` |
| `src/quantaris/api.py` | `27e7059d33528338e50261907306b5d4c189e48560ff7cafb85c82589b467532` |
| `src/quantaris/config.py` | `fa5dc248d7d1a43befc8414de28943225672df5e3cce4978a30249d3f52a5084` |
| `src/quantaris/schemas.py` | `13207e3d688e468fdd025957dc8b2249f5c78e45542dbeb719ecdbeceef1c6b1` |
| `src/quantaris/domain.py` | `ea2bfa1a0ce80a11ac8a3149ec7b890e95e6d327b6b5591e17c9ab13c68c7d58` |
| `src/quantaris/engine.py` | `294affb66fb240093ff4bd02eacdc3f0ec35ced9e2947ae907274ae3b8071823` |
| `src/quantaris/storage.py` | `81cfc96d3e5eae9dcd83174c26c13c39f83b05bfe4ac7d95679e32c220b858e6` |
| `tests/test_history.py` | `07d5d1b002b7572f8b2d544f0dc8b7011d949d0ba4dd99c65b41a7d4884afd69` |
| `tests/test_catalog.py` | `5516bba04ddb7b1bde11946ee1f8a735b3f8560005d77d2fb875c169ab4dd204` |
| `tests/test_runtime.py` | `688720a591f2427739c3757e2c337ab8079751008fd50a481c90aa4fd07216bf` |
| `tests/test_domain.py` | `c415fc36de49b4a1fe233899219210544fcc57fb913ab0ae67a38de77fd04fdc` |
