# Technology stack

| Area | Phase 1 choice | Reason |
| --- | --- | --- |
| Core/ingestion | Python 3.13 async I/O | Available; single-process testable boundaries |
| API | FastAPI typed schemas | Read-only versioned OpenAPI |
| Values | Decimal | Exact text input/output; reject nonfinite values |
| History | SQLite | Transactional local storage without another service |
| UI | HTML/CSS/JavaScript | Same-origin read-only dashboard; no npm runtime |
| Rust/Tokio | Deferred | Revisit measured latency/throughput need |
| Next/React/TypeScript | Deferred | Revisit richer interaction/build requirements |
| PostgreSQL/ClickHouse | Deferred | Revisit multi-writer/hosted/analytic volume |
| NumPy/Polars/ML/CUDA | Deferred | No Phase 1 workload justifies dependency/hardware burden |
| Infrastructure | GitHub Actions, optional Docker | Provider-neutral; no cloud/Kubernetes/broker |

Exact dependency/action revisions live in manifests and workflows. ADR 0001 records alternatives; DEPENDENCY_POLICY.md governs changes. CPU-only operation is mandatory.
