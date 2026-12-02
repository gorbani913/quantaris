# Proposed controlled merge policy — DRAFT

This concrete proposal is **not approved**. Quantaris stays private on GitHub Free. No upgrade, public conversion, paid service or direct main push. Local controls can be bypassed by privileged users and are not server branch protection.

## Proposed operation after approval

Only ordinary approved-scope Phase 1 PRs could merge after an immediate successful eligibility audit. The audit cannot merge/approve. Until this policy is explicitly approved, no agent merge is permitted. Record owner approval source, policy hash, exact latest head, required CI run URLs, actual independent review provenance, acceptance and decision. Prefer GitHub squash merge; never force/main-push or rewrite history.

## Mandatory refusal conditions

- PR not open/ready, base not main, head unknown/changing, conflict/unknown compatibility.
- Required quality/security/browser missing, queued/running/cancelled/failed/non-success, stale SHA, untrusted producer or incomplete response. Latest retries supersede old results.
- Independent review absent/self-review; reviewed revision not ancestor; current source/config/policy hash missing/changed; report provenance unavailable.
- Unresolved critical/high or explicitly blocking finding; no committed remediation; relevant acceptance blocked/unverified; missing secret/high-risk attestation.
- Unresolved GitHub thread, active formal changes-requested review or unavailable/incomplete review response. Native review never manufactures formal GitHub approval.
- Owner approval absent or for another policy hash. A JSON flag or AI-authored approval cannot satisfy it.

## Proposed explicit owner approval

After controls are tested and independently reviewed, the owner may approve this exact proposal in an actual owner-authored Quantaris issue/PR comment with one exact line:

    APPROVE QUANTARIS MERGE POLICY SHA256 <SHA256-of-current-committed-policy-Git-blob>

Compute from committed LF Git blob bytes, never a mutable editor buffer. The gate fetches the actual comment through authenticated gh and checks owner identity, repository URL and exact digest. Edits invalidate approval. No agent may originate or infer owner approval. The owner may post directly or explicitly instruct the orchestrator to record the owner's actual approval through authenticated gh, stating its source and time. Recording that decision is not an independent GitHub reviewer approval. Until an actual owner decision exists, no approval comment may be created. This proposed channel awaits owner approval.

## Review attestation contract

Sensitive changes also require a separate exact-PR/head owner approval line:

    APPROVE QUANTARIS SENSITIVE CHANGE PR <number> HEAD <exact-40-character-head-SHA>

This may be an additional line in the same actual owner comment, or a separately fetched owner comment supplied with --owner-change-comment. Generic policy approval alone never authorizes sensitive changes. The gate computes the PR diff against the exact current main base, including deletions/renames and Unicode paths. Its conservative path rules cover CI/hooks/gates/build settings, core configuration/financial/domain/data/API files, architecture/security/risk/engineering policy and named credential/auth/risk/execution/order paths. See SENSITIVE_EXACT/SENSITIVE_PREFIXES for the executable classification. Semantic review must additionally reject any sensitive or out-of-phase change hidden under an ordinary filename; these local checks cannot replace real independent judgment.

The initial policy requires one actual uninvolved reviewer covering the complete manifest. Several scoped reports cannot be silently relabeled as one global review; run a fresh nonauthor review or explicitly design/review an aggregate contract later. Review report bytes must exist unchanged in both the claimed reviewed commit and current head; replacing findings/report requires renewed provenance.

Commit JSON with schema_version=1, repository=gorbani913/quantaris, pull_request, actual reviewer_id, author_ids, independent=true, reviewed_commit, source_manifest (every required path -> {"sha256": "canonical-Git-blob-digest"}), review_report/report_sha256, findings, acceptance_criteria and security_attestation. Legacy bare digest strings remain valid. The explicit algorithm label prevents public source hashes next to service filenames being mistaken for API credentials; the same exact 64-character digest/content comparison is mandatory, and no secret-scanner rule is suppressed. source_paths() in scripts/merge_gate.py defines exact scope. Reviewed commit must already contain identical source; evidence-only follow-up commits may preserve review validity.

Each finding has severity, boolean blocking, open/resolved status and committed resolution_evidence paths for blockers. Critical/high block regardless of a false blocking flag. Each acceptance item has id, passed status and committed evidence paths. Security attests no unauthorized secrets/no unresolved high risk in addition to real passing security CI. Hashes establish provenance, not the independence/quality of an invented identity; real execution ledger/review remains required.

## Excluded decisions

This proposal would not authorize live/private trading, financially critical execution/methodology, hard limits, credentials/auth changes, destructive migrations, material architecture/gate changes, production/customer activation or Phase 2. Separate explicit owner approval remains required. Implementing/testing this draft enables no automatic merging.
