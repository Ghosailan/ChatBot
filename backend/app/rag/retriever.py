"""
Retriever — the read-path of the RAG pipeline.

Given a user query, this:
  1. Detects (or accepts) the query language
  2. Embeds the query with the same OpenAI model used at ingestion time
  3. Searches Qdrant, filtered by language, for the top-k most similar chunks
  4. Applies the similarity threshold gate to decide if we're confident
     enough to attempt an answer (hallucination-prevention layer #1)

The generator (next phase) will consume `RetrievalResult` and never call
Qdrant or OpenAI embeddings directly — this keeps grounding logic in one
place and easy to test in isolation.
"""

import logging

from app.config import settings
from app.rag.embeddings import EmbeddingService
from app.rag.language import detect_language
from app.rag.vector_store import VectorStore, get_vector_store
from app.schemas.knowledge import Language
from app.schemas.rag import RetrievalResult, RetrievedChunk

logger = logging.getLogger(__name__)


class Retriever:
    def __init__(
        self,
        vector_store: VectorStore | None = None,
        embedding_service: EmbeddingService | None = None,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
    ):
        self._vector_store = vector_store or get_vector_store()
        self._embedding_service = embedding_service or EmbeddingService()
        self._top_k = top_k or settings.RAG_TOP_K
        self._threshold = similarity_threshold if similarity_threshold is not None else settings.RAG_SIMILARITY_THRESHOLD

    @property
    def threshold(self) -> float:
        return self._threshold

    async def retrieve(
        self,
        query: str,
        language: Language | None = None,
        category: str | None = None,
    ) -> RetrievalResult:
        resolved_language = language or detect_language(query)

        query_vector = await self._embedding_service.embed_text(query)

        raw_results = self._vector_store.search(
            query_vector=query_vector,
            top_k=self._top_k,
            language=resolved_language.value,
            category=category,
        )

        # Language-filtered search can legitimately return nothing if that
        # language isn't indexed yet (e.g. English before translations are
        # added) — fall back to an unfiltered search so we don't dead-end.
        if not raw_results and language is None:
            logger.debug("No results for language=%s, retrying without language filter", resolved_language.value)
            raw_results = self._vector_store.search(
                query_vector=query_vector,
                top_k=self._top_k,
                language=None,
                category=category,
            )

        chunks = [
            RetrievedChunk(
                content=r["content"],
                score=r["score"],
                category=r.get("category", ""),
                source_id=r.get("source_id", ""),
                language=r.get("language", resolved_language.value),
                actions=r.get("actions", []),
            )
            for r in raw_results
        ]

        is_confident = bool(chunks) and chunks[0].score >= self._threshold

        logger.debug(
            "Retrieved %d chunks for query (top score=%.3f, threshold=%.2f, confident=%s)",
            len(chunks),
            chunks[0].score if chunks else 0.0,
            self._threshold,
            is_confident,
        )

        return RetrievalResult(chunks=chunks, is_confident=is_confident)
