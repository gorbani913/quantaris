# Agent registry

The 18 provider-neutral roles below define responsibilities, inputs, outputs, authority and review in linked files. They are not claims of 18 concurrent agent processes. Actual execution and assigned file ownership are in AGENT_HANDOFFS.md.

| Role | Definition |
| --- | --- |
| Engineering Orchestrator | [engineering-orchestrator](../../agents/engineering-orchestrator.md) |
| Product Management | [product-management](../../agents/product-management.md) |
| Project Management | [project-management](../../agents/project-management.md) |
| Principal Architecture | [principal-architecture](../../agents/principal-architecture.md) |
| Quantitative Research | [quantitative-research](../../agents/quantitative-research.md) |
| Exchange Integration | [exchange-integration](../../agents/exchange-integration.md) |
| Backend Engineering | [backend-engineering](../../agents/backend-engineering.md) |
| Frontend Engineering | [frontend-engineering](../../agents/frontend-engineering.md) |
| Data Engineering | [data-engineering](../../agents/data-engineering.md) |
| AI and GPU Engineering | [ai-gpu-engineering](../../agents/ai-gpu-engineering.md) |
| DevOps and SRE | [devops-sre](../../agents/devops-sre.md) |
| Security Engineering | [security-engineering](../../agents/security-engineering.md) |
| Risk and Compliance | [risk-compliance](../../agents/risk-compliance.md) |
| Quality Assurance | [quality-assurance](../../agents/quality-assurance.md) |
| Independent Code Review | [independent-code-review](../../agents/independent-code-review.md) |
| Performance Engineering | [performance-engineering](../../agents/performance-engineering.md) |
| Documentation and Knowledge Management | [documentation-knowledge](../../agents/documentation-knowledge.md) |
| GitHub Engineering Governance | [github-engineering-governance](../../agents/github-engineering-governance.md) |

Workflow: Product acceptance -> PM task/dependencies -> Architecture/Security/Risk design -> assigned implementer -> independent QA -> independent Review -> Performance if relevant -> Documentation -> Orchestrator closure. GitHub Governance enforces issue/PR/check/review traceability throughout. One author cannot provide its own independent approval. Where independent processes or remote enforcement are unavailable, document the limitation and keep sensitive changes unmerged.

