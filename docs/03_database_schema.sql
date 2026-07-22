-- ================================================================
-- EKIP — Enterprise Knowledge Intelligence Platform
-- Phase 5: PostgreSQL Schema
-- Note: this file is for reference/documentation. The backend
-- creates the same schema via SQLAlchemy models + Alembic migrations
-- (see backend/app/db/models.py and backend/alembic/versions/).
-- ================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- for gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- for fuzzy/keyword search

-- ----------------------------------------------------------------
CREATE TABLE organizations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(255) NOT NULL,
    industry    VARCHAR(120),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ----------------------------------------------------------------
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id          UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email           VARCHAR(255) NOT NULL UNIQUE,
    full_name       VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role            VARCHAR(20) NOT NULL DEFAULT 'employee'
                        CHECK (role IN ('admin', 'manager', 'employee')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_users_org_id ON users(org_id);

-- ----------------------------------------------------------------
CREATE TABLE documents (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id        UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    uploaded_by   UUID REFERENCES users(id) ON DELETE SET NULL,
    filename      VARCHAR(500) NOT NULL,
    file_type     VARCHAR(20) NOT NULL,             -- pdf, docx, pptx, xlsx
    storage_path  VARCHAR(1000) NOT NULL,           -- MinIO object key
    category      VARCHAR(120),                     -- policy, sop, compliance, etc.
    status        VARCHAR(20) NOT NULL DEFAULT 'processing'
                        CHECK (status IN ('processing', 'indexed', 'failed')),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_documents_org_id ON documents(org_id);
CREATE INDEX idx_documents_status ON documents(status);

-- ----------------------------------------------------------------
CREATE TABLE document_chunks (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id   UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index   INTEGER NOT NULL,
    content       TEXT NOT NULL,
    token_count   INTEGER,
    page_number   INTEGER,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_chunks_document_id ON document_chunks(document_id);
CREATE INDEX idx_chunks_content_trgm ON document_chunks USING gin (content gin_trgm_ops);
CREATE INDEX idx_chunks_content_tsv ON document_chunks USING gin (to_tsvector('english', content));

-- ----------------------------------------------------------------
CREATE TABLE embeddings (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chunk_id      UUID NOT NULL REFERENCES document_chunks(id) ON DELETE CASCADE,
    vector_id     VARCHAR(255) NOT NULL,   -- Qdrant point id
    model_name    VARCHAR(255) NOT NULL,
    dimensions    INTEGER NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX idx_embeddings_chunk_id ON embeddings(chunk_id);

-- ----------------------------------------------------------------
CREATE TABLE queries (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id            UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id           UUID REFERENCES users(id) ON DELETE SET NULL,
    query_text        TEXT NOT NULL,
    expanded_queries  JSONB,
    answer            TEXT,
    confidence_score  FLOAT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_queries_org_id ON queries(org_id);
CREATE INDEX idx_queries_user_id ON queries(user_id);
CREATE INDEX idx_queries_created_at ON queries(created_at);

-- ----------------------------------------------------------------
CREATE TABLE agent_executions (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_id      UUID REFERENCES queries(id) ON DELETE CASCADE,
    agent_name    VARCHAR(120) NOT NULL,
    input         JSONB,
    output        JSONB,
    status        VARCHAR(20) NOT NULL DEFAULT 'success'
                        CHECK (status IN ('success', 'failed', 'skipped')),
    latency_ms    INTEGER,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_agent_exec_query_id ON agent_executions(query_id);
CREATE INDEX idx_agent_exec_agent_name ON agent_executions(agent_name);

-- ----------------------------------------------------------------
CREATE TABLE reports (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id        UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    generated_by  UUID REFERENCES users(id) ON DELETE SET NULL,
    report_type   VARCHAR(50) NOT NULL,   -- executive, department, compliance, audit
    title         VARCHAR(500) NOT NULL,
    storage_path  VARCHAR(1000) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_reports_org_id ON reports(org_id);

-- ----------------------------------------------------------------
CREATE TABLE knowledge_gaps (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id        UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    topic         VARCHAR(500) NOT NULL,
    query_id      UUID REFERENCES queries(id) ON DELETE SET NULL,
    description   TEXT,
    status        VARCHAR(20) NOT NULL DEFAULT 'open'
                        CHECK (status IN ('open', 'in_progress', 'resolved')),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_gaps_org_id ON knowledge_gaps(org_id);
CREATE INDEX idx_gaps_status ON knowledge_gaps(status);

-- ----------------------------------------------------------------
CREATE TABLE contradictions (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id         UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    document_a_id  UUID REFERENCES documents(id) ON DELETE CASCADE,
    document_b_id  UUID REFERENCES documents(id) ON DELETE CASCADE,
    chunk_a_id     UUID REFERENCES document_chunks(id) ON DELETE CASCADE,
    chunk_b_id     UUID REFERENCES document_chunks(id) ON DELETE CASCADE,
    description    TEXT NOT NULL,
    severity       VARCHAR(20) NOT NULL DEFAULT 'medium'
                        CHECK (severity IN ('low', 'medium', 'high')),
    status         VARCHAR(20) NOT NULL DEFAULT 'open'
                        CHECK (status IN ('open', 'reviewing', 'resolved')),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_contradictions_org_id ON contradictions(org_id);

-- ----------------------------------------------------------------
CREATE TABLE audit_logs (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id        UUID REFERENCES organizations(id) ON DELETE CASCADE,
    user_id       UUID REFERENCES users(id) ON DELETE SET NULL,
    action        VARCHAR(255) NOT NULL,
    endpoint      VARCHAR(500),
    method        VARCHAR(10),
    status_code   INTEGER,
    ip_address    VARCHAR(64),
    metadata      JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_audit_org_id ON audit_logs(org_id);
CREATE INDEX idx_audit_created_at ON audit_logs(created_at);
