from typing import Annotated, List, Optional, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    session_id: str
    user_id: str
    messages: Annotated[List[BaseMessage], add_messages]
    retrieved_context: List[str]
    retrieved_sources: List[str]
    tools_used: List[str]
    status: str  # RESOLVED | PENDING_APPROVAL | ESCALATED
    approval_id: Optional[int]
    ticket_id: Optional[int]
