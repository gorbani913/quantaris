# Dependency policy

Add a dependency only for an approved requirement after comparing standard-library options, license, maintenance, transitive surface and vulnerability evidence. Record exact runtime/dev versions in repository manifests/locks and keep reproducible installation commands. Pin third-party Actions to reviewed immutable commit SHAs; updates use reviewed PRs.

Run pip-audit on the runtime lock and a static source scan; maintain dependency update configuration where supported. A passing scanner is time-bound evidence, not proof of security. Resolve high/critical findings before merge; do not suppress or loosen a gate merely to pass.

No exchange SDK may introduce private credential/order execution implicitly. No CUDA/ML/native build stack without measured workload and compatibility evidence. Deterministic CI does not fetch market data or require secrets.
