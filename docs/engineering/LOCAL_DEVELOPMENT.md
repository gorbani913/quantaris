# Local development

Required: Python 3.13 and Git. Read the root README for authoritative installation steps and pinned manifests. Create a workspace-local virtual environment and install locked dependencies; no exchange keys are needed.

On Windows, use .venv/Scripts/python -m quantaris after installation. The service binds to 127.0.0.1:8000. QUANTARIS_SOURCE=fixture selects clearly labeled deterministic fixture input; public input uses only documented public venues. A fixture run is not evidence of live connectivity.

Verification commands provided by the implementation: python -m pytest --cov --cov-report=term-missing; ruff check .; bandit -r src -ll; pip-audit -r requirements.lock. Use the virtual environment executables. Actual command results belong in TEST_RESULTS.md.

Visit / for dashboard, /healthz for health, /api/v1/status for operational state, /api/v1/markets for markets, /api/v1/events for bounded replay, /metrics for metrics and /openapi.json for the executable contract. Stop with Ctrl+C and verify the process closes sockets/storage. Do not bind to public/LAN interfaces or configure private credentials.
