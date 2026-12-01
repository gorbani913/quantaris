# Automated testing

Local verification uses the virtual environment: python -m pytest --cov --cov-report=term-missing, ruff check ., bandit -r src -ll, pip-audit -r requirements.lock, and python scripts/validate_docs.py. Exact CI invocation/check names are controlled by actual workflows.

Deterministic automation covers core domain, adapter mock contracts, recovery, SQLite, API/config and dashboard assets. Coverage must enforce >=85% implemented core logic. Public probes and processing benchmark are separate evidence, with fixture/source labeling and measured duration semantics.

Workflow permissions default to read-only; third-party actions are SHA pinned. No exchange credentials or financial operations enter CI. Do not create empty Rust/Next success jobs while those components are absent. Packaging/docs/contract/performance gates must perform meaningful checks as introduced.

On failure capture command/run/revision and root cause, create remediation task, fix behavior, rerun relevant checks, update PR and obtain renewed review. Never hide findings or lower gates to green.
