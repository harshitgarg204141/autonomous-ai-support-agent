from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(String(32), primary_key=True, index=True)
    user_id = Column(String(64), nullable=False)
    item_name = Column(String(128), nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String(32), nullable=False)  # DELIVERED, SHIPPED, REFUNDED
    delivered_at = Column(DateTime, nullable=True)


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    user_id = Column(String(64), nullable=False)
    order_id = Column(String(32), nullable=True)
    issue_summary = Column(Text, nullable=False)
    priority = Column(String(16), default="MEDIUM")
    status = Column(String(32), default="OPEN")
    created_at = Column(DateTime, default=datetime.utcnow)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    order_id = Column(String(32), nullable=False)
    action_type = Column(String(32), nullable=False)  # REFUND
    amount = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(32), default="PENDING")  # PENDING, APPROVED, REJECTED
    reviewer_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    role = Column(String(16), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class TraceLog(Base):
    __tablename__ = "trace_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    user_query = Column(Text, nullable=False)
    agent_response = Column(Text, nullable=False)
    tools_used = Column(JSON, default=list)
    retrieved_docs = Column(JSON, default=list)
    escalated = Column(Boolean, default=False)
    latency_ms = Column(Integer, nullable=False)
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
