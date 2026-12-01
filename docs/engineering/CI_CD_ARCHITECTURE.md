# CI/CD architecture

Use provider-neutral GitHub Actions with read-only default permissions and immutable pinned third-party actions. Pull-request code receives no exchange credentials or privileged write token. Do not use privileged pull_request_target execution of untrusted changes.

Meaningful checks cover Python install/build, ruff, deterministic unit/contract/integration/recovery/API/dashboard validation, core line coverage >=85%, source security, dependency vulnerabilities, secrets, docs/contracts and repeatable performance regression where implemented. Add Rust/Next workflows only if corresponding components exist.

Live public exchange probes are separate opt-in operational verification, never required deterministic CI. CI cannot place orders. Release artifacts are development-only; production publishing requires explicit owner approval.

Inspect real workflow runs and remediate failures without weakening assertions. Save command, revision, output and run URL. Current check names/results are in workflow files and GITHUB_WORKFLOW_STATUS.md.
