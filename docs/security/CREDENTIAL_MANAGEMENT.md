# Credential management

Phase 1 requires and permits no exchange private credentials. Do not request secrets in chat, add them to environment examples, store them in SQLite/source, or use private endpoints. GitHub authentication is managed by supported CLI/connector mechanisms; never print tokens.

Exclude .env, private key files, local databases and credential caches from Git. Scan current changes/history where feasible and document scanner scope. If a secret appears, stop distribution, revoke at issuer and coordinate remediation; deleting text alone does not revoke it.

Future design only: customer-controlled OS-backed secret storage, explicit ownership, least-privilege keys, read-only permissions where appropriate, withdrawals disabled, rotation, audit and redacted logs. No custom cryptography. Implementing this architecture or private test requires separate owner authorization.
