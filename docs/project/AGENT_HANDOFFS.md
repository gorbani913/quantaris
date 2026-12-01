# Agent handoffs

## Initial ownership — 2026-12-01

| Native process | Logical roles / owned files | Output / verification boundary |
| --- | --- | --- |
| /root | Orchestrator, Backend, SRE, Governance; runtime/domain/API, .github, root README/status/handoff and actual evidence | Coordinates integration and verification; cannot be sole independent reviewer |
| /root/architecture_docs | Architecture, Product, PM, Docs, policy Security/Risk; agents/, documentation excluding exchanges and executed-result/remote/review evidence, AGENTS/CLAUDE/contribution/security/context/roadmap | Read directives, authored policies/ADRs/roles/requirements/runbooks; not source-code QA/review execution |
| /root/exchange_adapters | Exchange/Data protocol research; adapters/, tests/test_adapters.py, fixtures, docs/exchanges, public probe | Implemented Coinbase/BinanceUS; Bitrue offline restriction; compileall reported passed; tests/probe pending at initial handoff |
| Frontend process | See actual Orchestrator ownership record; static dashboard | Actual agent identity and browser/test results must be recorded before acceptance |
| Independent reviewer | To be assigned after code integration | Must identify revision and report findings/remediation independently |

## Architecture/Documentation handoff

Inputs: both owner directives, initial workspace inspection and Orchestrator's selected runtime/paths/commands. Decisions: ADRs 0001-0003. Public API source routes observed: /healthz, /api/v1/status, /api/v1/markets, /api/v1/events, /metrics, /openapi.json and /. Runtime paths src/quantaris/{domain,storage,config,engine,api,__main__}. Source tests were inspected for traceability; none are claimed executed by this documentation process.

Outputs: preserved source directives, 18 provider-neutral individual role definitions, authoritative context loader, requirements/acceptance/task ledger and substantive requested documentation. Primary regulatory source links recorded with 2026-12-01 review date; applicability unresolved.

Open concerns: actual checks/connectivity/startup/browser and independent review; remote protection/approval limitations; explicit event schema-version/replay compatibility audit; hardware data access limitations. Orchestrator must reconcile backlog/session/acceptance with actual final evidence.

Every later handoff records task/requirement, actual process/role, inspected revision, owned files, changes, executed commands/results, findings/severity, remaining blocker and next executable task.
