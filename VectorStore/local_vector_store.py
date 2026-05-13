import os
from typing import Any
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_community.embeddings import DashScopeEmbeddings


class LocalVectorStore:
    """Local persistent vector store powered by Chroma + DashScopeEmbeddings."""

    def __init__(
        self,
        persist_directory: str = "Storage/chroma",
        collection_name: str = "task_agent_messages",
    ):
        dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
        if not dashscope_api_key:
            raise ValueError("DASHSCOPE_API_KEY is not set")
        embeddings = DashScopeEmbeddings(
            model=os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v3"),
            dashscope_api_key=dashscope_api_key,
        )
        self._store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=persist_directory,
        )

    def upsert(self, doc_id: str, text: str, metadata: dict[str, Any] | None = None) -> None:
        """Insert or update one document in local Chroma collection."""
        if not text.strip():
            return
        self._store.delete(ids=[doc_id])
        payload = {"id": doc_id, **(metadata or {})}
        self._store.add_documents(
            documents=[Document(page_content=text, metadata=payload)],
            ids=[doc_id],
        )

    def delete(self, doc_id: str) -> None:
        self._store.delete(ids=[doc_id])

    def similarity_search(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Return top-k similar docs from local Chroma collection."""
        if not query.strip():
            return []
        results = self._store.similarity_search_with_score(query=query, k=max(1, top_k))
        normalized = []
        for doc, distance in results:
            doc_id = str(doc.metadata.get("id", ""))
            normalized.append(
                {
                    "id": doc_id,
                    "text": doc.page_content,
                    "metadata": doc.metadata,
                    # Chroma returns distance (lower is better), convert for UI sorting readability.
                    "score": 1.0 / (1.0 + float(distance)),
                }
            )
        return normalized
