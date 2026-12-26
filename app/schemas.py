from typing import Any, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., examples=["sess_001"])
    user_id: str = Field(..., examples=["cust_101"])
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    status: str  # RESOLVED | PENDING_APPROVAL | ESCALATED
    approval_id: Optional[int] = None
    ticket_id: Optional[int] = None
    tools_used: List[str] = []
    retrieved_sources: List[str] = []
    latency_ms: int


class ApprovalDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(APPROVED|REJECTED)$")
    reviewer_notes: Optional[str] = None


class ApprovalItem(BaseModel):
    id: int
    session_id: str
    order_id: str
    action_type: str
    amount: float
    reason: str
    status: str

    class Config:
        from_attributes = True


class TraceItem(BaseModel):
    id: int
    session_id: str
    user_query: str
    agent_response: str
    tools_used: List[str]
    retrieved_docs: List[str]
    escalated: bool
    latency_ms: int
    metadata_json: Optional[dict[str, Any]] = None

    class Config:
        from_attributes = True
