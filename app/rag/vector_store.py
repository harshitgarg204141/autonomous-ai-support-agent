from typing import List, Tuple
from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app.config import settings

EMBEDDING_DIM = 1536


class KnowledgeBaseStore:
    def __init__(self) -> None:
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection = settings.qdrant_collection
        self.embeddings = OpenAIEmbeddings(
            model=settings.openai_embedding_model,
            api_key=settings.openai_api_key,
        )

    def ensure_collection(self) -> None:
        existing = [c.name for c in self.client.get_collections().collections]
        if self.collection not in existing:
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
            )

    def upsert_documents(self, docs: List[dict]) -> int:
        self.ensure_collection()
        texts = [f"{d['title']}: {d['content']}" for d in docs]
        vectors = self.embeddings.embed_documents(texts)

        points = [
            PointStruct(
                id=idx + 1,
                vector=vec,
                payload={
                    "doc_id": doc["id"],
                    "title": doc["title"],
                    "category": doc["category"],
                    "content": doc["content"],
                },
            )
            for idx, (doc, vec) in enumerate(zip(docs, vectors))
        ]
        self.client.upsert(collection_name=self.collection, points=points)
        return len(points)

    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, str]]:
        self.ensure_collection()
        query_vector = self.embeddings.embed_query(query)
        hits = self.client.search(
            collection_name=self.collection,
            query_vector=query_vector,
            limit=top_k,
        )
        return [
            (hit.payload.get("title", "KB"), hit.payload.get("content", ""))
            for hit in hits
            if hit.payload
        ]


kb_store = KnowledgeBaseStore()
