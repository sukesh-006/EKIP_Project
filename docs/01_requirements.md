# EKIP — Enterprise Knowledge Intelligence Platform
## Phase 1: Requirement Analysis

### 1. Problem Statement
Organizations accumulate policies, SOPs, compliance documents, reports, and knowledge artifacts across disconnected drives, wikis, and shared folders. Employees waste time searching for the right version of a document, contradictory policies go unnoticed until an audit finds them, and gaps in documentation (a missing SOP, an undocumented process) are only discovered when something goes wrong. There is no single system that lets an organization *query* its own knowledge the way it would query a search engine, while also proactively surfacing risk (contradictions, compliance gaps, missing documentation).

### 2. Existing System Analysis
- **Shared drives / SharePoint**: store documents but offer only keyword file-name search, no semantic understanding of content.
- **Enterprise search (e.g. generic intranet search)**: indexes text but cannot reason across documents, summarize, or detect contradictions.
- **Standalone chatbots over a single PDF**: common in student/portfolio projects, but not multi-tenant, not role-aware, and not built for governance (audit trails, compliance, RBAC).
- **Manual compliance audits**: performed periodically by humans, expensive, and reactive rather than continuous.

### 3. Limitations of Existing Systems
- No semantic (meaning-based) retrieval — only keyword matching.
- No cross-document reasoning (e.g. "does our leave policy conflict with our remote-work policy?").
- No proactive knowledge-gap detection.
- No auditable, role-based access to knowledge operations.
- No unified reporting layer for compliance and knowledge health.

### 4. Proposed System
EKIP centralizes documents from multiple departments into a single ingestion pipeline, builds a semantic + keyword hybrid index, and exposes it through a multi-agent AI pipeline (LangGraph) capable of retrieval-augmented answering, summarization, contradiction detection, compliance checking, knowledge-gap discovery, and automated report generation — all behind role-based access control with a full audit trail.

### 5. Project Objectives
1. Ingest heterogeneous document types (PDF, DOCX, PPTX, XLSX, scanned/OCR) into a structured knowledge base.
2. Provide hybrid (semantic + keyword) search with cited, grounded answers.
3. Detect contradictions between documents/policies automatically.
4. Surface knowledge gaps from real query patterns.
5. Automate compliance checks against reference regulatory/policy documents.
6. Generate executive, departmental, and compliance reports on demand.
7. Provide an admin analytics layer for platform usage and knowledge health.
8. Enforce RBAC, JWT auth, rate limiting, and audit logging throughout.

### 6. Scope of Project
**In scope:** document ingestion, chunking, embeddings, hybrid vector search, RAG Q&A, summarization, contradiction detection, knowledge-gap detection, compliance checking, report generation, admin analytics, RBAC, Dockerized deployment, Kubernetes manifests, CI/CD, monitoring.
**Out of scope (for this build):** fine-tuning proprietary LLMs, real-time collaborative document editing, mobile native apps, SSO/SAML enterprise identity federation (JWT/OAuth2 only).

### 7. Functional Requirements
- FR1: Users register/login; roles = `admin`, `manager`, `employee`.
- FR2: Users upload PDF/DOCX/PPTX/XLSX documents; system extracts, OCRs (if scanned), chunks, and embeds content.
- FR3: Users query the knowledge base in natural language and receive a grounded answer with source citations.
- FR4: System detects and lists contradictions between document chunks on related topics.
- FR5: System detects knowledge gaps from queries with low retrieval confidence.
- FR6: System performs compliance checks of a target document against a reference regulation/policy document.
- FR7: Users generate PDF reports (executive / departmental / compliance).
- FR8: Admins view usage analytics, agent execution traces, and audit logs.

### 8. Non-Functional Requirements
- **Performance**: hybrid search returns in under ~1.5s for a 10K-chunk corpus on commodity hardware.
- **Scalability**: stateless FastAPI backend horizontally scalable behind Kubernetes; Qdrant/Postgres scale independently.
- **Security**: JWT auth, bcrypt password hashing, RBAC, rate limiting, encrypted storage credentials, audit logging.
- **Availability**: containerized services with health checks and readiness probes.
- **Maintainability**: modular service/agent boundaries, typed Pydantic schemas, migrations via Alembic.
- **Observability**: Prometheus metrics + Grafana dashboards, structured logging.

### 9. Use Cases
1. **Employee asks a policy question** → RAG pipeline retrieves + answers with citations.
2. **Manager uploads a new SOP** → ingestion pipeline processes and indexes it; contradiction agent flags conflicts with existing SOPs.
3. **Compliance officer checks a policy against a regulation** → compliance agent produces a structured gap report.
4. **Admin reviews weekly knowledge gaps** → dashboard surfaces top unanswered/low-confidence topics.
5. **Admin generates an executive report** → report agent compiles a PDF summary of knowledge health.

### 10. User Roles
| Role | Permissions |
|---|---|
| `admin` | Full access: users, org settings, analytics, all documents, audit logs |
| `manager` | Upload/manage documents, run compliance & contradiction checks, generate reports |
| `employee` | Search/query, view own history, read-only reports |

### 11. Project Feasibility Analysis
- **Technical**: built on mature, open-source components (FastAPI, Postgres, Qdrant, LangGraph); no proprietary model training required.
- **Economic**: runs on CPU-only hardware using compact embedding models; LLM calls are pluggable (local via Ollama for zero cost, or a hosted API).
- **Operational**: Docker Compose for local/dev; Kubernetes manifests provided for scaled deployment.
- **Schedule**: modular phased build (this repo) — ingestion/search core first, then agents, then infra/observability.
