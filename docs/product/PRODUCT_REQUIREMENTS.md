# Product requirements

Approved Phase 1 requirements are consolidated from the preserved [continuation directive](../project/directives/PHASE1_CONTINUATION_DIRECTIVE.md) and [exchange expansion directive](../project/directives/EXCHANGE_EXPANSION_DIRECTIVE.md). These supersede conflicting earlier Phase 1 requirements. Implementation evidence and mandatory pending gates are recorded in the authoritative [forty-condition acceptance report](../project/PHASE1_ACCEPTANCE.md), not inferred from this specification.

The immediate business objective is a reliable local public spot-market foundation for future analysis with approximately $1,000 personal capital. The longer-term subscription product is a future objective. Phase 1 does not establish profitability, executable arbitrage, strategy capacity, suitability, regulatory approval or expected returns. Unknown fees or trading constraints remain unknown; a public retail fee assumption is not the owner's actual account fee.

| ID | Approved Phase 1 outcome | Continuation acceptance conditions |
| --- | --- | --- |
| P1-ORG | Eighteen provider-neutral role definitions; real native-agent ownership, independent review and portable Codex/Claude handoff | 2-5 |
| P1-ARCH | Reproducible locked Python/FastAPI build, verified environment, measured Python/Rust and database decisions, replaceable domain/adapter/storage/API boundaries | 1,6-9 |
| P1-SAFE | Exclusive MARKET_DATA_ONLY mode; loopback API; no private transports, credentials, orders, transfers or switch capable of enabling trading | 30-32 |
| P1-ADAPTER | Standard public discovery, exact metadata, books, ticker/trade contracts, protocol-specific synchronization and error/rate-limit/latency/capability semantics | 10-14,16-18,23 |
| P1-EXCHANGE | At least five operational public venues: Coinbase, Binance.US, Kraken, Gemini, Bitstamp; current official eligibility assessment and disabled restricted/unverified candidates | 10-14 |
| P1-IDENTITY | Reviewed per-venue native asset identities; quarantine unknown/wrapped/staked claims; USD/USDT/USDC remain distinct; transfer compatibility never inferred | 15 |
| P1-CATALOG | Dynamic discovered catalog and verified quote-specific overlaps; configurable bounded multi-market monitoring; public metadata/volume/minimum/fee limitations disclosed | 13-15,25-26 |
| P1-BOOK | Bounded exact finite decimals, atomic valid books, duplicates/out-of-order/gap rejection, authoritative recovery and monotonic freshness | 16-19 |
| P1-DATA | Isolated batched durable history, bounded queues/backpressure, additive schemas, checkpoints/retention anchors, reconstructable historical replay, disk safety, backup/restore and explicit capacity assessment | 20-22,39 |
| P1-OBS | Separate received/source times and monotonic durations; health, errors/reconnects, freshness, processing/ingress/commit latency, queues, throughput, storage and resources | 18-19,23-25 |
| P1-UI | Local professional read-only dashboard: real public/explicit synthetic sources, catalog versus active subscriptions, identities/overlaps, exact depth, fees/constraints and stale/failure states | 25-26 |
| P1-TEST | Deterministic unit/property/contract/integration/API/concurrency/recovery/security/UI checks; core line coverage >=85%; representative offered-load and bounded public measurements | 18-24,27-28,39 |
| P1-GOV | GitHub Free/private/local gh workflow; linked issue/feature branch/PR; pinned actual CI and scanners; installed hooks and fail-closed latest-head review/CI/security/acceptance merge audit | 29-37 |
| P1-ACCEPT | Independent source review, remediated blockers, actual evidence/limitations, updated risks and forty-condition report; explicit owner approval of concrete merge policy before any automatic merge | 5,29,33-40 |

As a local operator, the owner must be able to start Quantaris even when another application owns port8000, see the actual reserved loopback URL, inspect discovered versus monitored markets across five venues, distinguish stale or invalid depth, and stop without silently losing accepted history. No unrelated listener may be terminated. Current startup documentation uses `http://127.0.0.1:8001/`; the launcher selects and prints an available port rather than assuming that every workstation always uses8001.

As a future researcher, the owner must be able to retrieve bounded history and reconstruct supported retained checkpoints/events with explicit historical/stale provenance, while preserving venue-specific synchronization. A historical book must never become current tradable data merely because it can be reconstructed. A 5GiB configured storage maximum and seven-day age policy are controls, not a guarantee that all data for that duration fits. Backup files require separate lifecycle/storage management.

As a reviewer or replacement provider, a human, Codex or Claude Code must be able to reconstruct scope, decisions, current source/review/remote state, failures and next tasks from the repository. Native AI review is distinct from formal GitHub account approval. Local Git hooks and audits are compensating controls and cannot provide administrator-proof server branch protection. The private repository remains on GitHub Free; no upgrade or paid runner is required.

Deferred and unauthorized: Phase 2 opportunity detection/ranking, triangular or cross-venue profitability calculations, executable sizing, paper trading, private account/balance/order interfaces, real trades/transfers, strategy backtesting, GPU strategy execution, subscriber billing and production release. Future interface specifications do not authorize implementations or private API calls. New phase, live financial action, paid service and controlled merge policy approval each require the owner's explicit decision as applicable.
