# Independent exchange expansion review

Date: 2026-12-01, America/Los_Angeles. Reviewer: native process `/root/dashboard` acting as Independent Code Review and QA. Author: `/root/exchange_adapters`. Reviewed on `feature/13-phase1-continuation` over base `3a1136a3f81086a65d627a0ca156df3a003b3ef8`, with the source fingerprints below. This is an actual independent source review, not a GitHub approving identity or a fabricated repository approval.

**Disposition: approved for the Phase 1 public-data scope, subject to final repository quality gates. No blocking adapter review finding remains for the fingerprinted source.** This reviewer authored the dashboard and browser harness; those files require a different independent reviewer and are excluded from this adapter approval. Root runtime/persistence and governance are reviewed by other assigned processes.

## Findings and remediation

| ID | Severity | Observed issue | Independently verified disposition |
| --- | --- | --- | --- |
| EXP-REV-01 | Medium | Gemini post_only/limit_only and other native restrictions were flattened to generic online status | Resolved: Market retains native_status and trading_restrictions; Gemini, Coinbase and Bitstamp preserve relevant flags. UI renders these fields. Metadata regression passed. |
| EXP-REV-02 | Medium | Kraken CRC alone did not prevent an exact duplicate from refreshing local freshness | Resolved: bounded 256 envelope fingerprints suppress exact recent replay, source timestamps preserve microsecond ordering and regressions fail closed. An unexpected second snapshot is rejected after initialization, including after fingerprint eviction; reconnect obtains a new parser/snapshot. Duplicate, out-of-order, late snapshot and recovery regressions passed. |
| EXP-REV-03 | Medium | Decimal JSON metadata could reach str-typed wire contracts without fixed-format normalization | Resolved: optional_decimal normalizes numerical metadata and tickers to finite nonnegative bounded exact strings; raw binary float/bool input is rejected. Coinbase/Binance/three new venue fields and typed metadata regressions inspected. |
| EXP-REV-04 | High resource-integrity risk | Fixed-format conversion occurred before length/exponent validation, permitting a tiny extreme exponent to amplify into a huge allocation | Resolved: input type/length/integer bit bounds and Decimal finite/sign/exponent/digit/adjusted bounds are checked BEFORE format; fixed output is also length bounded. Positive/negative/zero extreme exponents and ordinary scientific-string normalization regressions independently passed. No allocation attack was executed at gigabyte scale. |

## Protocol and safety review

- Coinbase's established full-connection sequence validation is preserved; control envelopes consume slots without creating false market gaps, and genuine missing slots still fail closed. Normalized book predecessor remains the preceding accepted book event. Public market-trade transport uses the same connection sequence guard and does not infer aggressor side from maker side.
- Binance.US keeps metadata-based symbols, authoritative REST snapshot after stream opening, buffered range bridging, overlap handling and duplicate/gap rejection. Only Binance.US hosts are used; international Binance is never a fallback.
- Kraken v2 parses numeric JSON through Decimal, applies all updates before CRC, truncates to subscribed depth, checks top 10 asks then bids with preserved zero precision, and validates every message CRC before publishing. The independent official checksum answer 3310070434 passes. Failed validation does not commit parser sides; reconnect requires an authoritative snapshot.
- Gemini uses the current core public full-snapshot parameter (`snapshot=-1`) with differential depth, validates U/u ranges and duplicate IDs, and converts documented nanosecond timestamps to milliseconds. Its catalog is metadata-based, spot-only, bounded and globally paced; derivatives are filtered. Native order-mode restrictions remain visible.
- Bitstamp anchors on an authoritative same-connection snapshot, then uses source microtimestamps for ordering/duplicate rejection and periodic snapshots for recovery. It does not invent a contiguous sequence or checksum. US_INC metadata excludes non-spot products. Exact trade string fields are required.
- Public HTTP does not follow redirects, bounds decoded body size, enforces timeouts and preserves exact numeric lexemes. HTTP 418/429 expose a bounded Retry-After cooldown. All three new adapters have deterministic cooldown tests.
- Registry explicitly enables five public venues and keeps US-restricted Bitrue disabled. No private API key, JWT exchange authentication, account data, order submission, withdrawal, transfer or real transaction path was added.
- Fee metadata distinguishes public schedules from actual account fees. Unknown fees remain null. Binance.US's published standard rate and pair-specific caveat, Kraken/Gemini retail assumptions and Bitstamp/Coinbase unavailable-account/challenge limitations remain explicit. A public fee reference is not executable profitability or legal/account approval.

Primary protocol sources inspected by this reviewer on 2026-12-01: [Kraken v2 book checksum](https://docs.kraken.com/exchange/guides/websockets/book-checksum-v2), [Gemini current stream reference](https://developer.gemini.com/websocket/streams), [Bitstamp public WebSocket reference](https://www.bitstamp.net/websocket/v2/). Bitstamp's dynamic page did not expose readable text to the browser extraction tool; source/fixture/live-wire evidence and author's documented references were inspected instead. Source assertions are scoped to the implemented public interfaces.

## Executed verification and evidence

- Independently executed `python -m pytest tests/test_adapters.py tests/test_adapters_expansion.py tests/test_dashboard.py -q`: **45 passed in 3.88s** (44 adapter cases + 1 authored dashboard behavior suite). The dashboard case is validation evidence, not this author's independent UI approval.
- Independently executed Ruff on all adapter source and affected tests/browser scripts: passed. JS syntax and authored UI DOM contract checks passed separately.
- Official Kraken CRC vector, repeated price changes/depth truncation, duplicate and regressing source-time handling, second-snapshot replay after fingerprint eviction, Gemini inclusive ranges/nanoseconds, Bitstamp snapshot anchors, metadata exactness/restrictions, rate cooldown, all-five public trade subscriptions and legacy compatibility are covered by the affected deterministic tests.
- Actual installed Edge fixture browser passed catalog API integration, discovery/active/overlap distinctions, exact depth, safe HTTPS fee links, search, supplementary explicitly synthetic 123-market pagination bounded 50 rows/page, mobile 390px overflow, API 503 stale invalidation/recovery and zero unexpected browser errors. Evidence: `BROWSER_CONTINUATION_RESULTS.json`. This one-market fixture is not five-venue public coverage.
- This reviewer independently executed the full PUBLIC application/browser check outside the restricted network sandbox. It passed in**214.14 seconds**: **3557 discovered markets, 15 active subscriptions, 74 quote-separated overlapping pairs, five venues with fresh valid books**, persisted events, visible real public catalog/overlaps and zero browser console errors. Bitrue remained restricted. Evidence: `BROWSER_PUBLIC_RESULTS.json`. Duration includes paced Gemini startup and teardown; it is not 214 seconds with all five venues simultaneously healthy.
- Public browser evidence exposed retired ADA records retained in raw history. The dashboard active monitor now filters with current status.active_markets and gives those keys precedence over cached catalog selection; regression passed. Historical invalid records are not active subscriptions.
- Inspected author-produced `docs/exchanges/EXPANSION_CONNECTIVITY_RESULTS.json` and `FINAL_PROTOCOL_RECHECK.json`. Final-source Kraken/Gemini/Bitstamp BTC-USD and ETH-USD each show snapshot/delta application, valid reconstructed books, typed ticker and observed trade samples. Earlier Gemini ETH trade-idle 35-second outcome remains recorded rather than overwritten or falsely represented as a book failure. This reviewer did not execute the author's final protocol recheck.

## Limits

No order execution, financial profitability, account-specific fee, geographic/trading eligibility approval, full cross-network transfer compatibility or long-term availability claim follows from this review. Bitstamp lacks protocol checksum/contiguous sequencing; periodic anchors and fail-closed core validation remain required. Gemini full metadata startup is slow because public pacing is respected. Unknown cross-venue asset identities must remain venue-scoped in the core catalog; USD/USDT/USDC remain separate. Trade adapters are implemented and verified interfaces; this approval does not claim a complete persisted trade analytics/reconciliation product.

Root's extended multi-venue soak/load, architectural acceptance, security scans and hosted CI outcomes must be recorded separately. Any final formatting or source changes must be checked against these fingerprints and receive focused rereview where behavior changes.

## Reviewed source fingerprints

SHA-256 is shown for both canonical Git LF text (CRLF normalized to LF, matching .gitattributes) and actual working-copy bytes. These are content hashes, not Git commit object IDs. The review document and authored dashboard are intentionally not self-hashed here.

| File | Canonical LF SHA-256 | Working-copy SHA-256 |
| --- | --- | --- |
| `src/quantaris/adapters/base.py` | `220e999570421a0699d026ab01721bcfef6123d07603131b6962df3fc5d7f261` | `220e999570421a0699d026ab01721bcfef6123d07603131b6962df3fc5d7f261` |
| `src/quantaris/adapters/http.py` | `744b18a7094b8b61db58a3dd9f2e21f9c4986ae7e5282949daa2c6c404a784ba` | `744b18a7094b8b61db58a3dd9f2e21f9c4986ae7e5282949daa2c6c404a784ba` |
| `src/quantaris/adapters/coinbase.py` | `8aae39d98627590a79e6c06217f39907ba7a6d0f79173a33cee168ed8b1cd988` | `8aae39d98627590a79e6c06217f39907ba7a6d0f79173a33cee168ed8b1cd988` |
| `src/quantaris/adapters/binance_us.py` | `4e20b802685762cc554c27c72f9482e60c12cd1855b182bcdad7f789789feb7d` | `4e20b802685762cc554c27c72f9482e60c12cd1855b182bcdad7f789789feb7d` |
| `src/quantaris/adapters/bitrue.py` | `2e0b8b9c29816540fc0afe4dcf00e5c6301258bf39fac41a2d0708964b2ae613` | `2e0b8b9c29816540fc0afe4dcf00e5c6301258bf39fac41a2d0708964b2ae613` |
| `src/quantaris/adapters/kraken.py` | `3249c149aa7165be4cb580c42a0f43de4ff8a7172b65c3942dcba380d68f29e6` | `3249c149aa7165be4cb580c42a0f43de4ff8a7172b65c3942dcba380d68f29e6` |
| `src/quantaris/adapters/gemini.py` | `2c76a9ecf73ad9b78ced1502b101eb5913e2e3eb6694c9b3d0fd72f868ad782b` | `2c76a9ecf73ad9b78ced1502b101eb5913e2e3eb6694c9b3d0fd72f868ad782b` |
| `src/quantaris/adapters/bitstamp.py` | `c2a9e350ed3aab8c5f6b6b9ff72554872e002809f408ab2a96cc7df98e5b153d` | `c2a9e350ed3aab8c5f6b6b9ff72554872e002809f408ab2a96cc7df98e5b153d` |
| `src/quantaris/adapters/registry.py` | `d289c6835c854482d481db10231698568024e5fa72ffc95e8737cf2541d86952` | `d289c6835c854482d481db10231698568024e5fa72ffc95e8737cf2541d86952` |
| `src/quantaris/adapters/__init__.py` | `9e1ba4a38b01c160be39c5c36ed2e1a3b215b879530db74531c9d7428ca9eafe` | `9e1ba4a38b01c160be39c5c36ed2e1a3b215b879530db74531c9d7428ca9eafe` |
| `tests/test_adapters.py` | `4c4d055eba33639c5bdb0e0f19d25d0731d1f7ed1fb35e6cb219cfe62e89f78b` | `4c4d055eba33639c5bdb0e0f19d25d0731d1f7ed1fb35e6cb219cfe62e89f78b` |
| `tests/test_adapters_expansion.py` | `5ffcfad45bc7a16e981cf25bb346884e61989fca14e0f4b42e93cd85b275ebe3` | `5ffcfad45bc7a16e981cf25bb346884e61989fca14e0f4b42e93cd85b275ebe3` |
