# Deployment architecture

Phase 1 is one local single-user Python service on Windows with a virtual environment. API/dashboard bind to loopback. No public tunnel, LAN binding or router forwarding: an unauthenticated local API is not a hosted design.

Outbound access uses configured official public HTTPS/WSS endpoints. No credentials or financial actions are configured. Store history in ignored local storage. Shutdown cancels collectors, closes sockets and persistence cleanly.

Docker Compose is optional if it improves reproducibility and the local daemon is usable. Tests and startup must support CPU-only operation without Docker/WSL/GPU. Record inspected hardware/tool evidence in LOCAL_ENVIRONMENT.md. Production/customer hosting, authentication and release require later authorization.
