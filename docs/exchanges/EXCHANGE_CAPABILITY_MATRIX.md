# Exchange capability matrix

Verified source review: 2026-12-01. Classification applies to this US/California Phase 1 deployment. Public network accessibility is a separate test from account eligibility, licensing, contractual permission and market eligibility. This document is engineering research, not legal approval.

| Exchange | Deployment classification | Phase 1 implementation | Protocol validation | Private trading |
|---|---|---|---|---|
| Coinbase Advanced Trade | Public market data only | Public spot discovery + level2 snapshots/deltas | Channel sequence continuity; rebuild on reconnect/gap | Absent; separate owner authorization and eligibility review required |
| Binance.US | Public market data only | Public exchangeInfo + REST depth + buffered WS depth diff | U/u overlap bridge, duplicate discard, gap fail closed | Absent; California listed supported by official help page |
| Bitrue | Restricted | Offline documented parser and adapter that rejects all connections | No undocumented incremental sequencing assumed | Absent; official Terms section 6 excludes United States |
| Kraken | Pending verification | Integration specification only | Proposed v2 book CRC32 implementation | Absent |
| Gemini | Pending verification | Integration specification only | Current core WS protocol review required; v2 is archived | Absent |
| Bitstamp | Pending verification | Integration specification only | Snapshot/recovery semantics must be established | Absent |
| Crypto.com Exchange | Pending verification | Integration specification only | Proposed book u/pu continuity | Absent |

Future international candidates OKX, Bybit, KuCoin, Gate.io, MEXC and Bitfinex are unsupported pending independent US/California terms and public-data permission review. They are not fallback hosts when an initial endpoint refuses access.

Official evidence and live probe limits are recorded in the individual exchange files and `CONNECTIVITY_RESULTS.json` when a probe has actually run. Fixtures are synthetic and never connectivity evidence. Adapter methods contain no account, balance, order, cancellation, transfer or withdrawal operations.
