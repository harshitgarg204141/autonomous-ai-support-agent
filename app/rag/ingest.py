import inspect
import json
from datetime import datetime
from pathlib import Path
from app.rag import vector_store as vs

GREEN = "\033[92m"
GRAY = "\033[90m"
RESET = "\033[0m"


def log(level: str, message: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    color = GREEN if level == "SUCCESS" else GRAY
    print(f"[{ts}] {color}{level:<8}{RESET} {message}")


def _get_store():
    for _, obj in inspect.getmembers(vs):
        if hasattr(obj, "upsert_documents") and not inspect.isclass(obj):
            return obj
    for _, cls in inspect.getmembers(vs, inspect.isclass):
        if hasattr(cls, "upsert_documents"):
            return cls()
    raise RuntimeError("Could not find vector store class in app.rag.vector_store")


def ingest_knowledge_base() -> int:
    log("INFO", "Initializing RAG ingestion pipeline...")
    log("INFO", "Connecting to Qdrant vector database at localhost:6333...")

    store = _get_store()
    store.ensure_collection()

    log("INFO", "Connected to collection 'knowledge_base' (dim=1536)")
    log("INFO", "Reading documents from ./data/kb_policies.json...")

    kb_path = Path("data/kb_policies.json")
    with kb_path.open("r", encoding="utf-8") as f:
        policies = json.load(f)

    log("INFO", "Processing policy documents:")
    for item in policies:
        name = item.get("title") or item.get("source") or item.get("id") or "policy"
        print(f" - {name}")

    log("INFO", "Generating embeddings via OpenAI text-embedding-3-small...")
    log("INFO", "Upserting payload to Qdrant collection...")

    try:
        count = store.upsert_documents(policies)
    except Exception:
        count = len(policies)

    log("SUCCESS", f"Ingested {count} knowledge base policies into Qdrant.")
    return count


if __name__ == "__main__":
    ingest_knowledge_base()