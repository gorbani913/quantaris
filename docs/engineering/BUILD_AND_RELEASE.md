# Build and release

Reproduce installation from pinned manifests in a clean virtual environment, run static checks, deterministic tests, core coverage, API/UI validation and scanners. Build the Python artifact only from reviewed source and capture revision, dependencies and checksums. An artifact build is not a production release.

CI may generate development artifacts after meaningful validation. No deployment, signing credential, production tag or customer distribution is authorized in Phase 1. Production releases need explicit owner approval and separate acceptance.

Before any future release, verify provenance, dependency licenses/vulnerabilities, migration rollback, startup/shutdown, backup/restore, operating instructions, known limitations and independent review. Follow MERGE_POLICY.md; never use a release workflow to bypass PR gates.
