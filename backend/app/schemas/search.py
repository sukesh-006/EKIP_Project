from datetime import datetime

from pydantic import BaseModel, ConfigDict


class QueryRequest(BaseModel):
    query: str
    top_k: int | None = None


class SourceChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    content: str
    score: float


class AgentTraceItem(BaseModel):
    agent_name: str
    status: str
    latency_ms: int


class QueryResponse(BaseModel):
    query_id: str
    answer: str
    confidence_score: float
    sources: list[SourceChunk]
    trace: list[AgentTraceItem]


class QueryHistoryItem(BaseModel):
    id: str
    query_text: str
    answer: str | None
    confidence_score: float | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
