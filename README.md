# Autonomous AI Customer Support & Resolution Agent

An end-to-end, production-style autonomous customer support agent built with **FastAPI**, **LangGraph**, **Retrieval-Augmented Generation (RAG)**, **PostgreSQL**, and **Qdrant**.

Unlike basic chatbots, this system orchestrates multi-step tool calling, enforces **Human-in-the-Loop (HITL)** approvals for sensitive actions (such as high-value refunds), maintains persistent conversation context, and records full **response traces** for answer-quality evaluation.

---

## Architecture

```mermaid
flowchart TD
    User[Customer Query] --> API[FastAPI /api/v1/chat]
    API --> PG[(PostgreSQL: Session History)]
    API --> Graph[LangGraph Orchestrator]

    subgraph LangGraph Agent Workflow
        Graph --> Retrieve[RAG Node: Qdrant Vector Search]
        Retrieve --> Reason[LLM Reasoning & Tool Selection]
        Reason -->|Read-Only Tools| Tools[Order Lookup / Refund Eligibility / Ticket Creation]
        Tools --> Reason
        Reason -->|Sensitive Action e.g. Refund > $50| HITL[Create Pending Approval in PostgreSQL]
        Reason -->|Low Confidence / Frustrated User| Escalate[Escalate to Human Support Ticket]
        Reason -->|Grounded Answer| Final[Generate Grounded Response]
    end

    HITL --> Supervisor[Human Supervisor: /api/v1/approvals/decision]
    Supervisor --> Execute[Execute Approved Action & Update DB]
    Final --> Trace[(PostgreSQL: Response Trace & Latency Log)]
    Trace --> User
```

---

## Key Features

- **Knowledge-Base-Grounded RAG:** Indexes company policies (shipping, returns, warranties) into **Qdrant** and injects top-k retrieved context into every reasoning turn to prevent hallucinations.
- **Stateful Multi-Step Orchestration (LangGraph):** Routes queries dynamically between knowledge retrieval, backend tool execution, human approval gates, and escalation workflows.
- **Backend Tool Calling:**
  - `lookup_order`: Retrieves live order status, amount, and delivery date from PostgreSQL.
  - `check_refund_eligibility`: Evaluates return window and policy rules programmatically.
  - `create_support_ticket`: Logs structured support tickets for complex or escalated issues.
- **Human-in-the-Loop (HITL) Governance:** Automatically pauses sensitive operations (e.g., refund approvals exceeding $50) and queues them in PostgreSQL until a human agent approves or rejects via REST API.
- **Persistent Memory & Response Tracing:** Persists multi-turn conversation history per `session_id` and logs retrieved documents, tools invoked, latency (ms), and escalation status for observability and evaluation.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **API Framework** | FastAPI, Pydantic v2, Uvicorn |
| **Agent Orchestration** | LangGraph, LangChain, OpenAI API |
| **Vector Database (RAG)** | Qdrant |
| **Relational Database** | PostgreSQL, SQLAlchemy |
| **Infrastructure** | Docker, Docker Compose |

---

## Quick Start

### 1. Clone & Configure Environment
```bash
git clone https://github.com/harshitgarg204141/autonomous-ai-support-agent.git
cd autonomous-ai-support-agent
cp .env.example .env
# Add your OPENAI_API_KEY in .env
```

### 2. Start PostgreSQL & Qdrant
```bash
docker-compose up -d
```

### 3. Install Dependencies & Run Server
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 4. Ingest the Knowledge Base
```bash
curl -X POST http://localhost:8000/api/v1/kb/ingest
```

---

## API Walkthrough

### 1. Chat with the Agent
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess_001",
    "user_id": "cust_101",
    "message": "Can I get a refund for order ORD-1001? The item arrived damaged."
  }'
```

### 2. Review Pending Human-in-the-Loop Approvals
```bash
curl http://localhost:8000/api/v1/approvals/pending
```

### 3. Approve or Reject a Sensitive Action
```bash
curl -X POST http://localhost:8000/api/v1/approvals/1/decision \
  -H "Content-Type: application/json" \
  -d '{
    "decision": "APPROVED",
    "reviewer_notes": "Verified damage photo; refund approved."
  }'
```

### 4. Inspect Response Traces for Evaluation
```bash
curl http://localhost:8000/api/v1/traces/sess_001
```
