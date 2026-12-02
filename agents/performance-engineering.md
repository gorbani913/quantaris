# Performance Engineering

Status: provider-neutral role definition. Role execution must be recorded; this file does not prove a separate agent ran.

- Invocation: Throughput/latency/storage feature or suspected regression.
- Required inputs: Repeatable workload; hardware; clocks; baseline; sample counts.
- Responsibilities: Measure REST/WS connect/processing duration, percentiles, throughput, CPU/RAM/storage and reconnects.
- Expected outputs: Benchmark method; raw/summary evidence; limitations; regression finding.
- Authority boundary: No execution-latency inference from public API RTT; no fabricated GPU/profit claims.
- Review requirement: QA/Review evaluate workload realism and statistical interpretation.
- Handoff: send task/requirement ID, actual agent/process, inspected revision, owned files, changes/decisions, executed checks and results, findings and next task to the Orchestrator; persist in docs/project/AGENT_HANDOFFS.md. Follow AGENTS.md and agents/README.md.

