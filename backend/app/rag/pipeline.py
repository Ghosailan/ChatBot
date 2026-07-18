"""
RAG pipeline orchestrator.

This is the single entry point the chat service calls. It owns the
hallucination-prevention decision: if retrieval isn't confident enough,
OpenAI generation is skipped entirely and the fallback message is returned
directly — this is both a safety measure and a cost optimization.
"""

import logging

from app.rag.generator import ResponseGenerator
from app.rag.language import detect_language
from app.rag.prompts import get_fallback_message
from app.rag.retriever import Retriever
from app.schemas.chat import ChatMessage
from app.schemas.knowledge import Language
from app.schemas.rag import RAGAnswer

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(
        self,
        retriever: Retriever | None = None,
        generator: ResponseGenerator | None = None,
    ):
        self._retriever = retriever or Retriever()
        self._generator = generator or ResponseGenerator()

    async def answer(
        self,
        query: str,
        history: list[ChatMessage] | None = None,
        language: Language | None = None,
    ) -> RAGAnswer:
        resolved_language = language or detect_language(query)
        history = history or []

        retrieval = await self._retriever.retrieve(query, language=resolved_language)

        if retrieval.is_empty or not retrieval.is_confident:
            logger.info(
                "Low-confidence or empty retrieval for query (top_score=%.3f) — returning fallback.",
                retrieval.chunks[0].score if retrieval.chunks else 0.0,
            )
            return RAGAnswer(
                answer=get_fallback_message(resolved_language),
                language=resolved_language.value,
                sources=[],
                answered=False,
            )

        answer_text = await self._generator.generate(
            query=query,
            context_chunks=retrieval.chunks,
            history=history,
            language=resolved_language,
        )

        sources = sorted({chunk.source_id for chunk in retrieval.chunks})

        # Only surface actions from chunks that individually clear the
        # confidence threshold — not every chunk in the top-k context —
        # so we never attach a phone/link from a loosely-related filler
        # chunk that merely rode along as context.
        actions = self._collect_actions(
            chunk for chunk in retrieval.chunks if chunk.score >= self._retriever.threshold
        )

        return RAGAnswer(
            answer=answer_text,
            language=resolved_language.value,
            sources=sources,
            answered=True,
            actions=actions,
        )

    @staticmethod
    def _collect_actions(chunks) -> list:
        """Deduplicate actions across chunks by (type, value/url)."""
        seen = set()
        actions = []
        for chunk in chunks:
            for action in chunk.actions:
                key = (action.type, action.value, action.url)
                if key not in seen:
                    seen.add(key)
                    actions.append(action)
        return actions


_rag_service_instance: RAGService | None = None


def get_rag_service() -> RAGService:
    global _rag_service_instance
    if _rag_service_instance is None:
        _rag_service_instance = RAGService()
    return _rag_service_instance
