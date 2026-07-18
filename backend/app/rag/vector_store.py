"""
Qdrant vector store wrapper.

Single place responsible for talking to Qdrant: connecting, ensuring the
collection exists with the right vector config, upserting points, and
running similarity search. The RAG retriever depends on this class, not
on qdrant_client directly, so the vector DB could be swapped later without
touching retriever.py.
"""

import logging
import uuid

from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    VectorParams,
)

from app.config import settings
from app.core.exceptions import KnowledgeBaseUnavailableError
from app.schemas.knowledge import Document

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(
        self,
        url: str | None = None,
        api_key: str | None = None,
        collection_name: str | None = None,
        vector_size: int | None = None,
    ):
        self._url = url or settings.QDRANT_URL
        self._collection_name = collection_name or settings.QDRANT_COLLECTION_NAME
        self._vector_size = vector_size or settings.OPENAI_EMBEDDING_DIMENSIONS

        try:
            if self._url.strip() == ":memory:":
                # Embedded, non-persisted instance — dev/testing convenience only.
                logger.warning(
                    "Qdrant running in ':memory:' local mode. Data will NOT persist "
                    "across restarts. Set QDRANT_URL to a real server for production."
                )
                self._client = QdrantClient(location=":memory:")
            else:
                self._client = QdrantClient(
                    url=self._url,
                    api_key=api_key or settings.QDRANT_API_KEY or None,
                )
        except Exception as exc:  # pragma: no cover - connection-time failure
            logger.error("Failed to initialize Qdrant client: %s", exc)
            raise KnowledgeBaseUnavailableError(f"Could not connect to Qdrant at {self._url}") from exc

    def ensure_collection(self) -> None:
        """Create the collection if it doesn't already exist. Idempotent."""
        try:
            exists = self._client.collection_exists(self._collection_name)
            if exists:
                logger.info("Qdrant collection '%s' already exists.", self._collection_name)
                return

            self._client.create_collection(
                collection_name=self._collection_name,
                vectors_config=VectorParams(size=self._vector_size, distance=Distance.COSINE),
            )
            # Newer Qdrant Cloud clusters require an explicit index on any
            # payload field used for filtering, or search() raises a 400
            # Bad Request ("Index required but not found"). We filter by
            # `language` on every search (see retriever.py), so this index
            # must exist from the moment the collection is created —
            # otherwise every fresh cluster hits this error on first use.
            self._client.create_payload_index(
                collection_name=self._collection_name,
                field_name="language",
                field_schema=PayloadSchemaType.KEYWORD,
            )
            logger.info(
                "Created Qdrant collection '%s' (size=%d, distance=cosine) with 'language' payload index",
                self._collection_name,
                self._vector_size,
            )
        except UnexpectedResponse as exc:
            logger.error("Qdrant collection setup failed: %s", exc)
            raise KnowledgeBaseUnavailableError("Failed to prepare the knowledge base collection.") from exc

    def upsert_documents(self, documents: list[Document], embeddings: list[list[float]]) -> int:
        """Upsert a batch of Documents with their pre-computed embeddings."""
        if len(documents) != len(embeddings):
            raise ValueError("documents and embeddings must be the same length")
        if not documents:
            return 0

        points = [
            PointStruct(
                # Qdrant point IDs must be UUID or unsigned int; we deterministically
                # derive a UUID from the document id so re-ingestion overwrites cleanly.
                id=str(uuid.uuid5(uuid.NAMESPACE_DNS, doc.id)),
                vector=vector,
                payload=doc.to_qdrant_payload(),
            )
            for doc, vector in zip(documents, embeddings)
        ]

        self._client.upsert(collection_name=self._collection_name, points=points)
        logger.info("Upserted %d points into '%s'", len(points), self._collection_name)
        return len(points)

    def search(
        self,
        query_vector: list[float],
        top_k: int = 4,
        language: str | None = None,
        category: str | None = None,
    ) -> list[dict]:
        """
        Similarity search with optional payload filtering.
        Returns a list of dicts: {score, content, language, category, source_id, ...}
        """
        must_conditions = []
        if language:
            must_conditions.append(FieldCondition(key="language", match=MatchValue(value=language)))
        if category:
            must_conditions.append(FieldCondition(key="category", match=MatchValue(value=category)))

        query_filter = Filter(must=must_conditions) if must_conditions else None

        try:
            results = self._client.query_points(
                collection_name=self._collection_name,
                query=query_vector,
                limit=top_k,
                query_filter=query_filter,
                with_payload=True,
            ).points
        except UnexpectedResponse as exc:
            logger.error("Qdrant search failed: %s", exc)
            raise KnowledgeBaseUnavailableError("Failed to search the knowledge base.") from exc

        return [
            {
                "score": point.score,
                **(point.payload or {}),
            }
            for point in results
        ]

    def count(self) -> int:
        return self._client.count(collection_name=self._collection_name, exact=True).count


_vector_store_instance: VectorStore | None = None


def get_vector_store() -> VectorStore:
    """Singleton accessor used across the app (ingestion script + retriever)."""
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStore()
    return _vector_store_instance
