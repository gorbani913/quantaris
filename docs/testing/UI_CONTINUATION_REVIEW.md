# Independent dashboard continuation review

Date: 2026-12-01. Actual reviewer: /root/exchange_adapters. Author: /root/dashboard. This reviewer did not author the dashboard, its deterministic DOM harness or browser scripts. Adapter implementation authored by this reviewer is excluded from this independent UI approval.

Status: **approved for the reviewed read-only UI scope after remediation; no blocking finding remains**. No GitHub account approval, merge or trading authorization is asserted.

| Finding | Severity | Reproduction and required resolution |
| --- | --- | --- |
| UI-CONT-01 | Medium | After a valid fresh status, a successful HTTP response containing JSON null assigns state.status=null before render validates it. render throws at snapshot.now_ms; error handling cannot invalidate the prior rendered book because state.status is false. Reproduced old depth FRESH while summary becomes0verified; freshnessTick then exits forever. Validate status shape before mutating accepted state, preserve old snapshot for fail-closed stale marking, and test null/malformed records. |

Executed independently: pytest tests/test_dashboard.py passed1 test in0.33s; node --check app.js passed. An in-memory extension of the author's existing Node harness (without changing source/tests) reproduced UI-CONT-01: after fresh fixture then response=null, stdout showed malformed-status-depth FRESH/fresh-summary0verified and assertion expectedSTALE failed. This is actual failure evidence,not a hypothetical claim.

Independently launched scripts/browser_smoke.py against an isolated synthetic loopback service in installed Edge158.0.4370.33. UI_INDEPENDENT_BROWSER_RESULTS.json records pass: health200,mode/fixture/exact values,catalog/active distinction,shared-pair switch,safe HTTPS fee links,search/selection,explicitly synthetic123-market pagination bounded50rows,390px viewport without horizontal overflow,outage/recovery,no unexpected console/page errors. Source service/browser were owned and stopped. Inspected artifacts/dashboard-continuation.png visually; clear source/safety labels and separate catalog/monitor/fees/resources are present. This screenshot came from the author's fixture run; independent browser result is separate.

Source observations: financial strings remain strings; display-only bps truncation uses string slicing with full-value title and explicit explanatory note. DOM textContent/creation avoids untrusted HTML insertion. External fee links require HTTPS,no embedded credentials,and noopener/noreferrer. Unknown fee values remain unavailable; no balances,trades,profit or executable arbitrage claims appear. Quote filter preserves USD/USDT/USDC distinctions. Catalog paging bounds live DOM rows to50; active monitor excludes retired subscriptions and current status selection takes precedence over cached catalog. Monotonic local age expires hung-request freshness. Cached catalog is explicitly labeled; market status is independently polled. Accessibility includes labels,table headings,keyboard focus and mobile overflow check.

Review limitation: actual five-venue public browser run was executed by the UI author,not repeated by this reviewer; its BROWSER_PUBLIC_RESULTS.json reports5 fresh venues,3557 discovered,15active and74canonical overlaps after214.14s. Independent local browser and source/DOM checks support UI behavior separately; they do not establish long-run exchange reliability or API legal permission. Final hosted CI/security and reviewed commit still require actual root evidence.

## Remediation verification

UI-CONT-01 is resolved. Author validates required status root, timestamps, arrays and nested book/exchange records before replacing last accepted state. Independent source rereview confirmed ordering; newly added successful-null/null-book/null-exchange/null-timestamp/string-books regressions pass and preserve stale state through timer ticks before valid recovery. Reviewer reran pytest tests/test_dashboard.py:1 passed in0.34s; Node syntax and scoped Ruff passed. The exact original in-memory reproduction now outputs STALE and exit0.

Reviewer independently repeated the real Edge fixture browser after correction. UI_INDEPENDENT_BROWSER_RESULTS.json now explicitly records malformed HTTP200 null cannot retain fresh books and valid response recovers, alongside prior catalog/paging/mobile/outage checks. No unexpected console/page errors; owned service/browser closed. This verification uses synthetic fixture data and does not claim another public five-venue run.

No blocking UI finding remains at the fingerprints below. Current status active-markets precedence excludes retired book state even if catalog is cached; display-only ratio truncation retains exact title and note. Future behavior changes require focused review; hosted CI/security, backend independent findings, governance controls and final revision acceptance remain root-owned separate gates.

## Final reviewed source fingerprints

SHA256 canonical LF text. No self-authored adapter or review-document approval is implied.

| File | SHA256 |
| --- | --- |
| `src/quantaris/static/app.js` | `51f67ea1b8586722b55a618fb64c8cfe10701cf8c2422c19babab1c0d61ffc30` |
| `src/quantaris/static/app.css` | `26aab3c819e8bb5085ef59583c7d9d7cfeaafcf35e755d87a8b42148c849f78f` |
| `src/quantaris/static/index.html` | `cfcff119f1ef7af49f93fe6e3f56675e62e451788cdb41f482b1c60a81686286` |
| `tests/test_dashboard.py` | `d0ff12279ffd6b447d7affb360b9788819eb315e6a4d076a1db4eee9d680ff0b` |
| `scripts/browser_smoke.py` | `fb31e4677d41915af0077cb48bc228592c945605b5a0b9b231845d04ad58d7a7` |
| `scripts/public_dashboard_verify.py` | `5ebb9725c92e7cf2603e73c852a3c84d23ab7a67230d17871a4e9a437f09135f` |
