# Security architecture

Phase 1 minimizes authority: public exchange reads, local loopback API, local event database, and no private credentials or financial transport. Configuration cannot grant trading permission. Protocol payloads and stored/replayed events remain untrusted input.

Validate finite prices/quantities, symbols, sequences, response size and user selectors. Restrict outbound targets to official configured venues. Serve dashboard assets same-origin, render text safely, avoid wildcard CORS and reject unexpected hosts/origins as implemented/tested. Treat bind-address safety as an enforced runtime invariant.

CI runs with least privilege and no exchange secrets. Lock dependencies, pin reviewed actions and review update PRs. Redact logs and expose sanitized error categories. Scanner evidence is recorded separately.

Future identity/authorization/credential isolation is proposed, not implemented: owner-scoped account/strategy/risk records, OS-backed credential protection and explicit trading permissions with withdrawals disabled. Any credential or auth architecture change needs explicit owner approval and independent security review before implementation.
