# Agent handoff

Read AGENTS.md, PROJECT_CONTEXT.md, PROJECT_STATUS.md, docs/project/BACKLOG.md, docs/project/PHASE1_ACCEPTANCE.md, reviews and actual Git/PR state. The supplied directives are preserved under docs/project/directives; GitHub governance takes precedence for Git instructions.

Current branch: feature/phase1-foundation, based on initial main commit314e8ba. Root owns core runtime/governance/results; architecture_docs authored docs then reviews UI/governance; exchange_adapters authored adapters/research and ran public probes; dashboard authored UI/browser smoke then reviews core/adapters. Never count a role as an independent process or a GitHub approval.

Run the README install/start/check commands. Only MARKET_DATA_ONLY is accepted. Public source is default; fixture mode is clearly synthetic. Bind is loopback. Stop owned servers with Ctrl+C or script cleanup. Local `.venv`, database, raw data and scanner binaries are ignored. `requirements.lock` captures resolved dev/runtime dependencies and build backend; pyproject requires Python3.13.

Evidence: docs/exchanges/CONNECTIVITY_RESULTS.json and CONNECTIVITY_REPORT.md; docs/testing/BROWSER_RESULTS.json and BENCHMARK_RESULTS.json; docs/project/GITHUB_CONFIGURATION_RESULTS.json. Core max_levels was raised to100000 after a real Coinbase snapshot (~38000 total levels) exceeded10000 per side; repeat probe passes without trimming. Single-level microbenchmark excludes IO/network and is not execution latency.

Next steps: finish independent review/remediation, run all local gates and Gitleaks, commit verified milestone, push feature branch, open linked PR, monitor actual Actions, remediate; update this handoff and acceptance. Remote protections unavailable on current private-repo plan; keep PR unmerged absent equivalent verified mandatory controls. Never enable live trading, alter risk/credential architecture, release production, or start Phase2 without explicit owner authority.
