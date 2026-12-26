import json
from langchain_core.messages import SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from app.agent.state import AgentState
from app.agent.tools import AGENT_TOOLS
from app.config import settings
from app.rag.vector_store import kb_store

llm = ChatOpenAI(
    model=settings.openai_model,
    temperature=0,
    api_key=settings.openai_api_key,
).bind_tools(AGENT_TOOLS)

TOOL_MAP = {t.name: t for t in AGENT_TOOLS}


def retrieve_kb_node(state: AgentState) -> dict:
    last_user_msg = state["messages"][-1].content
    results = kb_store.search(str(last_user_msg), top_k=3)
    sources = [title for title, _ in results]
    context = [f"[{title}] {content}" for title, content in results]
    return {"retrieved_context": context, "retrieved_sources": sources}


def agent_reasoning_node(state: AgentState) -> dict:
    kb_block = "\n".join(state.get("retrieved_context", [])) or "No relevant KB articles found."
    system_prompt = SystemMessage(
        content=(
            "You are an Autonomous AI Customer Support & Resolution Agent.\n"
            f"Current session_id: {state['session_id']} | user_id: {state['user_id']}\n\n"
            "Rules:\n"
            "1. Always ground policy answers in the Knowledge Base context below.\n"
            "2. Use `lookup_order` and `check_refund_eligibility` before promising any refund.\n"
            "3. If a refund is eligible and `requires_human_approval` is True, call `request_refund_approval` "
            "and inform the customer that a supervisor is reviewing it.\n"
            "4. If the issue cannot be resolved or the customer requests a human, call `create_support_ticket` "
            "with priority HIGH to escalate.\n\n"
            f"Knowledge Base Context:\n{kb_block}"
        )
    )
    response = llm.invoke([system_prompt] + state["messages"])
    return {"messages": [response]}


def execute_tools_node(state: AgentState) -> dict:
    last_msg = state["messages"][-1]
    tool_messages = []
    tools_used = list(state.get("tools_used", []))
    status = state.get("status", "RESOLVED")
    approval_id = state.get("approval_id")
    ticket_id = state.get("ticket_id")

    for call in last_msg.tool_calls:
        name = call["name"]
        args = call["args"]
        tools_used.append(name)

        result = TOOL_MAP[name].invoke(args)

        if name == "request_refund_approval" and isinstance(result, dict):
            status = "PENDING_APPROVAL"
            approval_id = result.get("approval_id")
        elif name == "create_support_ticket" and isinstance(result, dict):
            status = "ESCALATED"
            ticket_id = result.get("ticket_id")

        tool_messages.append(
            ToolMessage(content=json.dumps(result), tool_call_id=call["id"])
        )

    return {
        "messages": tool_messages,
        "tools_used": tools_used,
        "status": status,
        "approval_id": approval_id,
        "ticket_id": ticket_id,
    }


def route_after_reasoning(state: AgentState) -> str:
    last_msg = state["messages"][-1]
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        return "tools"
    return END


def build_support_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve_kb", retrieve_kb_node)
    workflow.add_node("agent", agent_reasoning_node)
    workflow.add_node("tools", execute_tools_node)

    workflow.set_entry_point("retrieve_kb")
    workflow.add_edge("retrieve_kb", "agent")
    workflow.add_conditional_edges("agent", route_after_reasoning, {"tools": "tools", END: END})
    workflow.add_edge("tools", "agent")

    return workflow.compile()


support_graph = build_support_graph()
