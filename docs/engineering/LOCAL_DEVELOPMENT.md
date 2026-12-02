# Local development

Required: Python3.13 and Git. The root [README](../../README.md) owns installation steps and pinned dependency commands. Use the repository-local virtual environment. No exchange keys, Node package install, Rust toolchain, GPU or external database is required for the implemented service.

Run .\\.venv\\Scripts\\python.exe -m quantaris from D:\Quantaris. Use its printed loopback URL; the verified workstation uses8001 because8000belongs to unrelated Docker software. `--port 8001 --strict-port` requests an exact port. --fixture explicitly selects deterministic synthetic input. Do not run two processes against the same database.

Verification uses python -m ruff format --check ., python -m ruff check ., python -m mypy, python -m pytest --cov, python -m bandit and python -m pip_audit -r requirements.lock from the virtual environment. scripts/quality_gate.py orchestrates the documented gates; scripts/install_hooks.py installs the versioned pre-push ref guard. Read its CLI help before running optional online checks.

Visit / for dashboard, /healthz for application identity, /api/v1/status for live state, /api/v1/catalog for discovery/selection, /api/v1/events for bounded persisted pages, /api/v1/replay for historical reconstruction and /openapi.json for the contract. Read [operations](../operations/OPERATIONS_RUNBOOK.md) for startup timing, safe stop and storage capacity.

CI uses deterministic fixtures and installed Chromium. Optional public probes and reliability tools must be explicitly run against public endpoints; their evidence cannot be inferred from fixture success. Read PROJECT_STATUS.md, HANDOFF.md, actual Git status and open PR checks before resuming from another coding provider.
