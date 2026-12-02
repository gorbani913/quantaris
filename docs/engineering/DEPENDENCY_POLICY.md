# Dependency policy

Add a dependency only for an approved requirement after comparing standard-library options, license, maintenance, transitive surface and vulnerability evidence. Record exact runtime/dev versions in repository manifests/locks and keep reproducible installation commands. Pin third-party Actions to reviewed immutable commit SHAs; updates use reviewed PRs.

Run pip-audit on the runtime lock and a static source scan; maintain dependency update configuration where supported. A passing scanner is time-bound evidence, not proof of security. Resolve high/critical findings before merge; do not suppress or loosen a gate merely to pass.

No exchange SDK may introduce private credential/order execution implicitly. No CUDA/ML/native build stack without measured workload and compatibility evidence. Deterministic CI does not fetch market data or require secrets.

## Permanent maintenance ownership

The GitHub Engineering Governance Agent owns weekly triage of existing Dependabot proposals and new security/dependency notices. The configured ecosystems are pip and github-actions; the existing Dependabot configuration is weekly. This is a provider-neutral recurring responsibility, not a new paid service or a claim that an agent runs unattended. Track actual work in docs/project/DEPENDENCY_MAINTENANCE.md.

For each candidate inspect official release notes, upstream tag/commit and immutable Action SHA, license, supported Python/Node/runner versions, changed APIs/defaults and security/transitive risk. Synchronize the actual candidate manifest and resolved lock; do not test a different installed version or reuse another PR's results. Major WebSockets updates require deterministic compatibility across Coinbase, Binance.US, Kraken, Gemini and Bitstamp, plus bounded public checks where appropriate and allowed. No test may use private credentials or submit orders.

Process individually against current main: inspect/merge main without rewriting history, run required local checks and independent review, commit honest provenance/evidence, push normally, obtain latest-head remote CI and run the approved merge validation/authorization audit. A successful candidate merges only within explicit owner authority; revalidate every remaining PR after main changes. Unsafe or unnecessary updates are deferred with a concrete reason, not forced through by lowering assertions/scanners. Record final local/remote main synchronization and report the disposition of every candidate.

The owner specifically authorized controlled processing/merging of PRs15-18, including their majors, conditional on all gates. This does not grant all future majors, sensitive architecture/gate changes, releases, paid services, private trading or Phase2. The permanent role may triage and prepare future proposals; merge only what is actually authorized and defer/escalate the rest. Remain GitHubFree/private.

Pre-push admission includes only named development branches plus dependabot/pip/ and dependabot/github_actions/, matching configured ecosystems. It does not allow all dependabot refs, tags or other namespaces. Main, deletion, non-fast-forward and unverifiable ancestry refusal remain unchanged; committing review evidence into a bot head is not a hook bypass or merge authorization. Other mandatory gates and reviewer provenance are not relaxed.


For Actions, Python pip-audit does not cover bundled JavaScript. Inspect the pinned official upstream production lock/SBOM and shipped main/post bundles; use an advisory scan without installing/executing untrusted package scripts. Preserve raw findings, exact versions and advisory URLs. Distinguish dev-only/unshipped/platform-specific findings from reachable shipped paths; scanner severity alone is not proof of exploitation. Unresolved high/critical candidate risk blocks merge; do not suppress findings, silently waive risk or claim app scans cleared upstream JS. Track retained-baseline assessment separately and do not certify it clean without evidence.
