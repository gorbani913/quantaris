# Quality gates

A work package is eligible only when acceptance behavior is demonstrated, relevant deterministic tests pass, implemented core domain line coverage is at least 85%, static/style/build/API/UI checks pass, scanners have no unresolved high/critical findings, docs are updated and an actual independent review has no blocking findings.

Financially critical precision/book modules need adversarial boundary/failure tests and independent quantitative, QA and security scrutiny; coverage alone is insufficient. No fake success workflows, disabled assertions or threshold reductions.

Live public probe unavailability must be reported precisely; fixtures cannot substitute for an externally verified integration claim. Required remote checks/reviews/protections must be confirmed before merge. Plan/permission restrictions are documented blockers with compensating controls, not implicit permission to bypass.

Subsequent changes to mandatory gates require explicit owner approval. A sensitive PR additionally follows MERGE_POLICY.md.
