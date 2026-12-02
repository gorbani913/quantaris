# Work breakdown

Original WP01-WP10 are preserved; issue13groups the continuation, not a project restart.

| Work package | Current lead/requirements | Dependencies | Delivered scope |
| --- | --- | --- | --- |
| WP01organization/governance | root/docs;P1-ORG,P1-FREE-GOV | Existing Git |18roles, context/ledger; Free/private compensating hooks/audits and DRAFT policy |
| WP02architecture/environment | root/Architecture/SRE;P1-ARCH | WP01 | ADR0004Python/Rust/worker/storage comparison and measured triggers; actual CPU/RAM/GPU/SATAHDD |
| WP03security/risk | root/Security;P1-SAFE | WP02 | Exclusive read-only mode/loopback; finite inputs, scanning and future execution boundary |
| WP04adapter contract | exchange_adapters;P1-ADAPTER | WP02/03 | Exact public market/book/trade/ticker contracts and venue-specific continuity |
| WP05public expansion | exchange_adapters;P1-COVERAGE | WP04 | Five enabled public venues; restricted Bitrue; dated candidate/eligibility/fee matrix |
| WP06integrity/history | root;P1-BOOK,P1-STORAGE | WP04 | Canonical identities, bounded workers/credits, schema3/cursors/checkpoints/replay/retention/backup/capacity |
| WP07measurements | root/Performance;P1-OBS | WP05/06 | Real public service/reliability/resources and synthetic offered/durable throughput with limits |
| WP08local dashboard | dashboard/root;P1-UI,P1-CATALOG | WP06/07 | Catalog/active/overlap/fees/depth, text safety/pagination/freshness and port reservation |
| WP09quality/governance | QA/Security/Governance;P1-TEST | Applicable source |335tests/coverage/types/scans, scoped/uninvolved review and actual PR14CI |
| WP10acceptance/delivery | root/QA/Docs;P1-ACCEPT | WP01-WP09 | Forty-condition reconciliation, actual final-head provenance and owner policy decision |

C01-C09 in BACKLOG provide current ownership, tests, evidence and outstanding status. Original remote issues1-10 and continuation13join via P1 IDs. Closure requires actual implementation/test/review/acceptance evidence, not generated files. Scope stops at Phase1.
