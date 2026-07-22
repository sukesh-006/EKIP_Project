# Phase 2: System Architecture

## 2.1 Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend Layer"]
        UI["Next.js 14 + TypeScript<br/>TailwindCSS + shadcn/ui"]
    end

    subgraph Gateway["API Gateway / Backend Layer"]
        API["FastAPI<br/>JWT Auth + RBAC + Rate Limiting"]
    end

    subgraph AI["AI Layer (LangGraph Multi-Agent)"]
        A1["Ingestion Agent"]
        A2["Embedding Agent"]
        A3["Retrieval Agent"]
        A4["Reasoning Agent"]
        A5["Summarization Agent"]
        A6["Contradiction Agent"]
        A7["Knowledge Gap Agent"]
        A8["Compliance Agent"]
        A9["Report Agent"]
        A10["Admin Intelligence Agent"]
    end

    subgraph Data["Data Layer"]
        PG[("PostgreSQL<br/>relational + metadata")]
        QD[("Qdrant<br/>vector store")]
        RD[("Redis<br/>cache + rate limit")]
        MI[("MinIO<br/>object storage")]
    end

    subgraph Cloud["Cloud / Ops Layer"]
        DOCKER["Docker"]
        K8S["Kubernetes"]
        PROM["Prometheus + Grafana"]
        CI["GitHub Actions CI/CD"]
    end

    UI -->|REST + JWT| API
    API --> A1 & A3 & A4 & A5 & A6 & A7 & A8 & A9 & A10
    A1 --> A2
    A2 --> QD
    A2 --> PG
    A3 --> QD
    A3 --> PG
    A4 --> RD
    A9 --> MI
    A1 --> MI
    API --> PG
    API --> RD
    API -.deployed on.-> K8S
    K8S -.built by.-> CI
    K8S -.observed by.-> PROM
```

## 2.2 Data Flow Diagram

```mermaid
flowchart LR
    U[User] -->|Upload Doc| ING[Ingestion Agent]
    ING -->|raw file| MINIO[(MinIO)]
    ING -->|extracted text| CHUNK[Chunker]
    CHUNK -->|chunks| EMB[Embedding Agent]
    EMB -->|vectors| QDRANT[(Qdrant)]
    EMB -->|chunk metadata| POSTGRES[(PostgreSQL)]

    U -->|Query| RET[Retrieval Agent]
    RET -->|semantic search| QDRANT
    RET -->|keyword search| POSTGRES
    RET -->|top-k chunks| REASON[Reasoning Agent]
    REASON -->|grounded answer| U
    RET -->|low confidence| GAP[Knowledge Gap Agent]
    GAP -->|gap record| POSTGRES

    REASON -->|related chunks| CONTRA[Contradiction Agent]
    CONTRA -->|conflicts| POSTGRES
    U -->|Compliance Check| COMP[Compliance Agent]
    COMP -->|findings| POSTGRES
    U -->|Generate Report| REPORT[Report Agent]
    REPORT -->|PDF| MINIO
```

## 2.3 Sequence Diagram — Query Flow

```mermaid
sequenceDiagram
    actor User
    participant FE as Next.js Frontend
    participant API as FastAPI
    participant RA as Retrieval Agent
    participant QD as Qdrant
    participant PG as PostgreSQL
    participant RS as Reasoning Agent
    participant LLM as LLM Client

    User->>FE: types question
    FE->>API: POST /search/query (JWT)
    API->>RA: run_query_graph(query)
    RA->>LLM: expand query (optional)
    RA->>QD: vector search(top_k)
    RA->>PG: keyword search / metadata
    RA-->>API: ranked chunks + confidence
    API->>RS: reason(chunks, query)
    RS->>LLM: generate grounded answer
    LLM-->>RS: answer + citations
    RS-->>API: answer
    API->>PG: persist Query + AgentExecution rows
    API-->>FE: answer + sources + trace
    FE-->>User: rendered answer with citations
```

## 2.4 Component Diagram

```mermaid
flowchart TB
    subgraph Backend
        Routers["API Routers<br/>auth / documents / search / ai / reports / admin"]
        Services["Services<br/>storage / vector_store / embeddings / llm_client / ingestion / ocr"]
        Agents["LangGraph Agents<br/>(10 nodes)"]
        DBLayer["DB Layer<br/>SQLAlchemy models + Alembic"]
        Middleware["Middleware<br/>audit log / rate limit / CORS"]
    end
    Routers --> Services
    Routers --> Agents
    Agents --> Services
    Services --> DBLayer
    Routers --> Middleware
```

## 2.5 Deployment Diagram

```mermaid
flowchart TB
    subgraph K8sCluster["Kubernetes Cluster"]
        subgraph NS["namespace: ekip"]
            FEDeploy["frontend Deployment (2 replicas)"] --> FESvc["frontend Service"]
            BEDeploy["backend Deployment (3 replicas)"] --> BESvc["backend Service"]
            PGStateful["postgres StatefulSet"] --> PGSvc["postgres Service"]
            QDStateful["qdrant StatefulSet"] --> QDSvc["qdrant Service"]
            RedisDeploy["redis Deployment"] --> RedisSvc["redis Service"]
            MinioStateful["minio StatefulSet"] --> MinioSvc["minio Service"]
            Ingress["Ingress Controller"] --> FESvc
            Ingress --> BESvc
        end
        Prom["Prometheus"] -.scrapes.-> BESvc
        Graf["Grafana"] -.queries.-> Prom
    end
    Internet((Internet)) --> Ingress
```
