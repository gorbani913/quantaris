# Component design

Settings validates MARKET_DATA_ONLY, public/explicit fixture source, loopback deployment, bounded subscriptions and resource limits. Unsafe trading modes fail closed.

Five public adapters own venue protocol parsing, discover complete available spot catalogs and emit exact normalized events. Asset identity is an explicit per-venue registry; public ticker coincidence cannot establish identity. Catalog selection uses verified same-pair overlap, quote preference and available public volume; selection proxies remain separate from actual venue volume.

Engine in runtime.py supervises independent discovery/stream tasks, bounded ingress, ordered book processing, periodic publication, selected-market metadata refresh and recovery. Optional ticker failure cannot prevent streaming. Venue discovery failure cannot stop other venues. Catalog generation guards reject stale asynchronous rebuilds; retired subscriptions release books and publication/checkpoint state. Completed or failed stream tasks are restarted with bounded backoff.

Domain book logic is network/storage-free and uses exact decimals. Snapshot, incremental sequencing, duplicate/out-of-order, crossing and freshness checks are atomic. Cached immutable top20 views avoid repeated full-depth sorting/copying on the receive loop. A periodic dirty flush ensures quiet-stream final updates are published.

HistoryStore defines the persistence port; EventStore is the SQLite implementation and BatchWriter owns durable batched commits. One thread owns ordered book work and another writer owns persistence. API/history/backup blocking work uses workers. These are scheduling boundaries within one Python process: CPU/GIL contention, disk throughput and host contention still exist and must be measured.

The API reads cached views and offloads large catalog serialization. The browser applies monotonic expiry even during hung polls, validates response shapes before replacing state and labels fixtures, unknown fees and proxy volumes explicitly. No browser-calculated profit is presented.

Future detector/risk/execution contracts remain architectural boundaries only. Rust can replace a measured CPU-bound port; a new history backend can replace HistoryStore without rewriting adapters. No distributed services, GPU workload, private credentials or execution engine are introduced.
