from datetime import datetime
from langchain_core.tools import tool

from app.config import settings
from app.db.database import SessionLocal
from app.db.models import ApprovalRequest, Order, SupportTicket


@tool
def lookup_order(order_id: str) -> dict:
    """Look up an order's details, amount, status, and delivery date by order_id."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.order_id == order_id).first()
        if not order:
            return {"found": False, "message": f"Order {order_id} not found."}
        return {
            "found": True,
            "order_id": order.order_id,
            "item_name": order.item_name,
            "amount": order.amount,
            "status": order.status,
            "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
        }
    finally:
        db.close()


@tool
def check_refund_eligibility(order_id: str) -> dict:
    """Check whether an order is eligible for a refund under the 30-day return policy."""
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.order_id == order_id).first()
        if not order:
            return {"eligible": False, "reason": f"Order {order_id} does not exist."}
        if order.status == "REFUNDED":
            return {"eligible": False, "reason": "Order has already been refunded."}
        if not order.delivered_at:
            return {"eligible": False, "reason": "Order has not been delivered yet."}

        days_since_delivery = (datetime.utcnow() - order.delivered_at).days
        if days_since_delivery > 30:
            return {
                "eligible": False,
                "reason": f"Delivered {days_since_delivery} days ago, outside the 30-day window.",
            }

        requires_hitl = order.amount > settings.refund_approval_threshold
        return {
            "eligible": True,
            "order_id": order.order_id,
            "amount": order.amount,
            "days_since_delivery": days_since_delivery,
            "requires_human_approval": requires_hitl,
        }
    finally:
        db.close()


@tool
def request_refund_approval(session_id: str, order_id: str, amount: float, reason: str) -> dict:
    """Queue a human-in-the-loop (HITL) approval request for refunds exceeding the auto-approval threshold."""
    db = SessionLocal()
    try:
        approval = ApprovalRequest(
            session_id=session_id,
            order_id=order_id,
            action_type="REFUND",
            amount=amount,
            reason=reason,
            status="PENDING",
        )
        db.add(approval)
        db.commit()
        db.refresh(approval)
        return {
            "approval_id": approval.id,
            "status": "PENDING_APPROVAL",
            "message": f"Refund of ${amount:.2f} for {order_id} queued for supervisor approval.",
        }
    finally:
        db.close()


@tool
def create_support_ticket(
    session_id: str, user_id: str, issue_summary: str, order_id: str = "", priority: str = "MEDIUM"
) -> dict:
    """Create a support ticket in PostgreSQL for escalations or unresolved customer issues."""
    db = SessionLocal()
    try:
        ticket = SupportTicket(
            session_id=session_id,
            user_id=user_id,
            order_id=order_id or None,
            issue_summary=issue_summary,
            priority=priority,
            status="OPEN",
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return {
            "ticket_id": ticket.id,
            "status": "OPEN",
            "message": f"Support ticket #{ticket.id} created with priority {priority}.",
        }
    finally:
        db.close()


AGENT_TOOLS = [
    lookup_order,
    check_refund_eligibility,
    request_refund_approval,
    create_support_ticket,
]
