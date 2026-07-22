# Phase 14: Resume Value

## Suggested Resume Bullets
- Designed and built **EKIP**, a multi-tenant enterprise knowledge platform with a **10-node LangGraph multi-agent pipeline** (ingestion, embedding, hybrid retrieval, RAG reasoning, summarization, contradiction detection, knowledge-gap discovery, compliance checking, report generation, admin analytics).
- Implemented **hybrid semantic + keyword search** over PostgreSQL and Qdrant, with query expansion and MMR-based reranking, achieving grounded, cited answers over a multi-document corpus.
- Built a **production-style FastAPI backend** with JWT auth, RBAC (admin/manager/employee), rate limiting, and a full audit-log trail persisted to PostgreSQL.
- Built a **Next.js 14 + TypeScript + TailwindCSS** enterprise dashboard with real-time analytics, document upload, and an AI-chat knowledge search experience.
- Containerized the full stack (Postgres, Qdrant, Redis, MinIO, backend, frontend) with **Docker Compose**; authored **Kubernetes manifests** for scaled deployment and a **GitHub Actions CI/CD** pipeline.
- Instrumented the platform with **Prometheus metrics and Grafana dashboards** for latency, throughput, and agent-execution observability.

## Skills Demonstrated (maps to Phase 14 requirement list)
| Area | Where it shows up |
|---|---|
| Generative AI / LLM Engineering | `llm_client.py`, all reasoning/summarization/compliance agents |
| RAG | `retrieval_agent.py` + `reasoning_agent.py` |
| LangGraph / Multi-Agent Systems | `backend/app/agents/graph.py` |
| MLOps | Dockerfiles, `docker-compose.yml`, health checks, model-loading strategy |
| Cloud Computing / Kubernetes | `k8s/*.yaml` |
| Enterprise Software Engineering | RBAC, audit logs, Alembic migrations, layered service architecture |

## Interview Talking Points
- Be ready to explain *why* a small CPU-friendly embedding model (`bge-small-en-v1.5`) was chosen over a larger one — a genuine engineering tradeoff (latency/cost vs. recall) rather than an accident, and how you'd swap it if given GPU budget.
- Be ready to walk through the LangGraph state object and explain how a query flows through retrieval → reasoning → (conditionally) contradiction/gap detection.
- Be ready to explain the audit-log/RBAC design and why it matters for an *enterprise* (vs. consumer) AI product.
