"""
Shared state object passed between LangGraph nodes for the query pipeline.
"""
from typing import Any, TypedDict


class RetrievedChunk(TypedDict):
    chunk_id: str
    document_id: str
    filename: str
    content: str
    score: float


class AgentTrace(TypedDict):
    agent_name: str
    status: str
    latency_ms: int


class QueryState(TypedDict, total=False):
    # inputs
    org_id: str
    user_id: str
    query: str
    top_k: int

    # working state
    expanded_queries: list[str]
    retrieved_chunks: list[RetrievedChunk]
    confidence_score: float

    # outputs
    answer: str
    knowledge_gap_flagged: bool
    contradiction_candidates: list[dict[str, Any]]

    # observability
    trace: list[AgentTrace]
