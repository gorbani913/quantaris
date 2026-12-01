# Security policy

Quantaris is under Phase 1 development; no production release or security certification is claimed. Only the current development line is maintained. Live trading and private exchange credentials are outside the authorized scope.

Report suspected vulnerabilities privately through GitHub private vulnerability reporting if it is available for this repository. Check repository Security settings; availability is recorded in `docs/project/GITHUB_WORKFLOW_STATUS.md`. If unavailable, contact the repository owner through an existing private channel. Do not put secrets, exploitable credential details or personal account data in a public issue. Routine non-sensitive defects can use the defect template.

Include affected revision, reproduction steps, impact and a minimal sanitized example. Stop sharing compromised credentials immediately and revoke them in the issuing service. Do not test against other users, bypass exchange restrictions, place orders or move funds.

Threat model, controls and response procedures live in `docs/security/` and `docs/operations/INCIDENT_RESPONSE.md`. Dependency and secret scanning reduce risk but do not prove absence of vulnerabilities. Authentication and credential storage are future designs requiring explicit approval before implementation.
