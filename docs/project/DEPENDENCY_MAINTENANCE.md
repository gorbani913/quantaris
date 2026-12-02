# Dependency maintenance ledger

Permanent owner: GitHub Engineering Governance Agent. Authorized batch: actual [owner directive](directives/DEPENDENCY_MAINTENANCE_AUTHORIZATION.md), [issue21](https://github.com/gorbani913/quantaris/issues/21). Stay private/GitHubFree; no Phase2, live trading, exchange credentials, paid service or production release.

## Candidate disposition

| PR | Candidate | Current disposition / evidence |
| --- | --- | --- |
| [15](https://github.com/gorbani913/quantaris/pull/15) | actions/checkout4.4.0 to7.0.1, official SHA3d3c42e5aac5ba805825da76410c181273ba90b1 | DEFERRED: production lock reports high Undici findings; shipped unpatched Agent/global dispatcher paths prevent blanket clearance. Official identity/Node24compatibility passed; security prerequisite did not. No merge/risk waiver. |
| [16](https://github.com/gorbani913/quantaris/pull/16) | actions/setup-python5.6.0 to7.1.0, SHA6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 | DEFERRED: production lock reports high Undici plus lower-severity findings; shipped networking risk unresolved. No clean newer official release verified. |
| [17](https://github.com/gorbani913/quantaris/pull/17) | actions/upload-artifact4.6.2 to7.0.2, SHAcf430e030ddbb5b0abf93d22962f4752f3646cd9 | DEFERRED: high shipped Undici/XML candidates and failed production lock scan. Lock also reports critical cross-spawn, but its Windows/batch precondition and missing bundle signatures must not be called actual Ubuntu RCE. |
| [18](https://github.com/gorbani913/quantaris/pull/18) | WebSockets16.1.1 to17.4, project>=17.4,<18 and exact lock17.4 | Actual candidate tested:359full cases pass,97.70%domain line/98.47%combined; all8real-transport cases on16.1.1/17.4;10public sessions across all5venues pass snapshot/delta/valid-book/fresh connection. Python advisory audit0known vulnerabilities. Final committed independent provenance/current-head CI/security/owner approval/gate and exact merge/main readback must be checked in PR18; no old green SHA substitutes. |

The three Action pins are still the latest verified official releases, with no clean newer patched release established. They are not merged simply because original Python CI was green. See [independent Action review](../testing/DEPENDABOT_ACTION_REVIEW.md) and [production advisory evidence](../testing/DEPENDENCY_ACTION_AUDIT_RESULTS.json). The report does not certify retained baseline Actions clean; their full bundled dependency assessment is continuing maintenance. Do not vendor/fork upstream bundles or lower scanners merely to finish the batch.

PR18's original range-only change retained lock16.1.1 and therefore did not test17. The maintenance candidate now pins17.4 and excludes earlier affected versions through a security minimum. The official17.4frame-count limit prevents excessive fragment allocation; identical baseline/candidate tests record the changed boundary without inventing a CVE. No adapter code change was needed. [WebSockets evidence](../testing/WEBSOCKETS_COMPATIBILITY.md) distinguishes loopback fixtures from bounded real public resubscriptions; neither is an SLO/executable-profit proof.

Root moved uncommitted governance work from the security-blocked local15preparation to18through a reversible stash/pop, preserving all content and leaving original Action PR heads unchanged. Current branch feature/18-websockets-maintenance contains the actual18candidate plus a nonrewriting merge of then-current maina1c0544. No force/main push or hook bypass. Push admission now names only the configured pip/github_actions bot ecosystems; main/deletion/non-fast-forward/unknown checks and merge procedure are unchanged. Permanent responsibility is triage/preparation, not unrestricted automatic authority.

## Permanent weekly procedure

1. Review configured weekly Dependabot proposals, security notices, current main and unrelated local work. Record actual candidate/head/base and owner scope; preserve history and privacy.
2. Verify official tag/SHA/release/license and runtime/runner/API/defaults. Audit the actual resolved Python lock or Action production lock/bundled graph with applicability assessment. Preserve open risks and defer unsafe/unnecessary candidates.
3. Reconcile each eligible candidate with current main using nonrewriting merges. Synchronize manifest, minimum security version and exact lock; confirm the installed version matches tests. No paid runner or private exchange key.
4. Run meaningful format/lint/types/precision/protocol/recovery/full-suite/coverage, all-five WebSocket real-transport compatibility, advisory/static/secrets and bounded public probes where appropriate. Public probes are opt-in and stateless, separate from CI.
5. Obtain actual uninvolved review and committed current-source/report provenance. Push through the ref guard, require exact-head remote quality/security/browser and run the unchanged controlled merge audit with actual owner sensitive authority as applicable. No invented formal approval or risk waiver.
6. Merge only individually authorized eligible updates; then revalidate every remaining candidate against the new main. A known security block stops before unnecessary unsafe CI execution. Record unchanged upstream lock/pin and updated-main mergeability/security status rather than claiming unexecuted current-head CI.
7. Verify actual merged tree and local/remote main equality, persist audit/results/deferred reasons and report. A permanent role may prepare future proposals but cannot infer approval for all future majors, sensitive changes, paid services, production or another phase.

## Remaining operating constraints

The long-running pre-maintenance collector uses the old installed16.1.1 and has approached its documented5GiBphysical history budget; it is separate from stateless17.4compatibility probes and no collected database was overwritten by those tests. Deployment must confirm actual installed dependencies after merge and preserve existing history during any required owned-process restart/rotation. No data purge or storage-limit relaxation is authorized by this ledger. Future source clocks, fees/private eligibility, retained Action risk and long-run availability remain unproven; Phase1completion is not production/trading approval.
