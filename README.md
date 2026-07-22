# EKIP — Enterprise Knowledge Intelligence Platform

An AI-powered platform that centralizes organizational documents and makes them queryable, auditable, and governable: hybrid RAG search with citations, contradiction detection, knowledge-gap discovery, compliance checking, and automated reporting — all behind RBAC and a full audit trail.

Built as a final-year B.Tech portfolio project with enterprise-grade architecture: FastAPI + LangGraph multi-agent backend, Next.js dashboard, Postgres + Qdrant + Redis + MinIO data layer, Docker Compose for local dev, Kubernetes manifests + Prometheus/Grafana + GitHub Actions for production deployment.

📄 Full documentation: [`docs/`](docs/) — requirements, architecture diagrams (Mermaid), SQL schema, research notes, resume talking points.

## What's actually running vs. what's config-only

This repo ships **real, tested, working code** for the application layer:
- Backend: 100% implemented, **14/14 automated tests passing** (`cd backend && pytest`), verified by actually running the suite, not just reading the code.
- Frontend: 100% implemented, **verified with a clean `npm run build`** — all 12 routes compile with zero TypeScript/lint errors.

The **infrastructure configs** (Kubernetes manifests, Prometheus/Grafana, CI/CD) are complete, valid (every YAML/JSON file passed a parser check), and ready to use — but they haven't been exercised against a live cluster, since that requires infrastructure this build environment doesn't have. Treat them as a correct, ready-to-deploy starting point, not as "verified in production."

## Scoping decisions (read this before your interview)

The original spec called for GPU-class models (`BAAI/bge-large-en-v1.5`, `Qwen2.5`, `Llama-3`, `Mistral`, `microsoft/trocr-base`) bundled directly into the app. That requires GPU infrastructure this project doesn't assume you have. Instead:

| Spec asked for | This build uses | Why |
|---|---|---|
| bge-large-en-v1.5 embeddings | **bge-small-en-v1.5** (384-dim) by default | CPU-friendly, ~130MB. Swap via `EMBEDDING_MODEL_NAME` + `EMBEDDING_DIMENSIONS` in `.env` if you have GPU. |
| Qwen2.5 / Llama-3 / Mistral (bundled) | **Pluggable OpenAI-compatible client** (`LLM_API_BASE`) | Works with local **Ollama** (free, offline, can literally run Llama-3/Qwen2.5/Mistral this way), OpenAI, Groq, or any compatible gateway — without hard-coding model weights into the repo. |
| microsoft/trocr-base OCR | **Tesseract** (`pytesseract`) | No GPU needed, mature, widely deployed. Swap in `app/services/ingestion.py` if you need TrOCR's accuracy on complex layouts. |
| facebook/bart-large-cnn summarization | Same pluggable LLM client, prompted for summarization | Avoids loading a second separate model; one inference path to operate. |

Every one of these is a real engineering tradeoff — be ready to explain it (see `docs/05_resume_value.md`).

## Architecture

10-node LangGraph multi-agent pipeline (Ingestion, Embedding, Retrieval, Reasoning, Summarization, Contradiction Detection, Knowledge Gap Discovery, Compliance, Report Generation, Admin Intelligence) behind a FastAPI backend with JWT auth + RBAC. Full diagrams: [`docs/02_architecture.md`](docs/02_architecture.md).

```
Next.js (frontend) → FastAPI (backend) → LangGraph agents → Postgres / Qdrant / Redis / MinIO
```

## Quickstart (Docker Compose — recommended)

**Prerequisites:** Docker Desktop, and optionally [Ollama](https://ollama.com) running locally for free/offline LLM inference.

```bash
# 1. Clone/unzip this repo, then from the root:
cp .env.example .env

# 2. (Optional but recommended) pull a local model via Ollama for free LLM inference:
ollama pull llama3

# 3. Start everything
docker compose up --build

# Frontend:      http://localhost:3000
# Backend docs:  http://localhost:8000/docs
# Grafana:       http://localhost:3001  (admin / admin)
# Prometheus:    http://localhost:9090
# MinIO console: http://localhost:9001  (ekipadmin / ekipadmin123)
```

Then open http://localhost:3000/register to create your organization and admin account, upload a document, and try Knowledge Search.

> **No Ollama / no LLM configured?** The app still works — retrieval, chunking, and the dashboard all function normally. The reasoning/summarization/contradiction/compliance agents fall back gracefully (they return the top matching passage instead of an LLM-generated answer) rather than crashing.

## Running the backend locally without Docker

```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env   # then point DATABASE_URL etc. at local services
alembic upgrade head       # or let the app auto-create tables on first run (dev only)
uvicorn app.main:app --reload
```

## Running tests

```bash
cd backend
pip install -r requirements.txt
pytest -v                       # unit tests — no external services needed (SQLite in-memory)
locust -f tests/load_test.py --host http://localhost:8000   # load test, needs a running stack
```

## Kubernetes deployment

```bash
docker build -t ekip-backend:latest ./backend
docker build -t ekip-frontend:latest ./frontend
kubectl apply -f k8s/
```

See `k8s/06-backend.yaml` for the HPA config (3–10 replicas, scales on CPU).

## Repository layout

```
docs/               Phase 1/2/5/13/14 documentation (requirements, architecture, SQL, research, resume)
backend/
  app/core/         config, security (JWT/bcrypt), rate limiting
  app/db/           SQLAlchemy models + session
  app/schemas/      Pydantic request/response models
  app/services/     storage (MinIO), vector_store (Qdrant), embeddings, llm_client, ingestion (parsing/chunking)
  app/agents/       all 10 LangGraph agents + graph.py orchestration
  app/api/          FastAPI routers (auth, documents, search, ai, reports, admin)
  alembic/          DB migrations
  tests/            pytest suite + locust load test
frontend/
  app/              Next.js 14 App Router pages (login, dashboard, search, upload, compliance, ...)
  components/       shared UI (Sidebar, AgentTrace, Card, Button, ...)
  lib/               API client
k8s/                Kubernetes manifests (namespace, config, all services, HPA, ingress)
monitoring/         Prometheus config + Grafana dashboard provisioning
.github/workflows/  CI: backend tests + frontend build + Docker image build
```

## Default RBAC roles

| Role | Can do |
|---|---|
| `admin` | Everything: manage users, view audit logs, all documents/reports/analytics |
| `manager` | Upload documents, run compliance/contradiction checks, generate reports, view analytics |
| `employee` | Search/query, view own history |

The first user created via `/register` becomes `admin`. Admins can invite `manager`/`employee` users from there (currently via API — an "Invite user" UI button is a natural next addition to the Admin Panel page).

## Known next steps

- Cross-encoder reranking for higher-precision retrieval at larger corpus sizes
- Streaming (SSE) answer generation in the search UI
- SSO/SAML for enterprise identity federation
- An actual load-test run against a staging deployment to get verified throughput numbers (the Locust script in `tests/load_test.py` is a starting point, not a benchmark result)
