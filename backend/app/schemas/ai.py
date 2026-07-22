from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SummarizeRequest(BaseModel):
    document_id: str
    summary_type: str = "executive"  # executive | department | compliance


class SummarizeResponse(BaseModel):
    document_id: str
    summary_type: str
    summary: str


class ContradictionCheckRequest(BaseModel):
    document_a_id: str
    document_b_id: str


class ContradictionOut(BaseModel):
    id: str
    document_a_id: str | None
    document_b_id: str | None
    description: str
    severity: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ComplianceCheckRequest(BaseModel):
    policy_document_id: str
    regulation_document_id: str


class ComplianceFinding(BaseModel):
    clause: str
    issue: str
    severity: str
    recommendation: str


class ComplianceCheckResponse(BaseModel):
    policy_document_id: str
    regulation_document_id: str
    findings: list[ComplianceFinding]
    overall_status: str


class KnowledgeGapOut(BaseModel):
    id: str
    topic: str
    description: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
