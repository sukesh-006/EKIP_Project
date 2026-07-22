from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportGenerateRequest(BaseModel):
    report_type: str = "executive"  # executive | department | compliance | audit
    title: str | None = None


class ReportOut(BaseModel):
    id: str
    report_type: str
    title: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalyticsSummary(BaseModel):
    total_documents: int
    total_queries: int
    avg_confidence: float
    open_knowledge_gaps: int
    open_contradictions: int
    queries_last_7_days: list[dict]
    top_agent_latency_ms: dict[str, float]
