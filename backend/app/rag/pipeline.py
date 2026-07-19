"""
RAG pipeline orchestrator.

This is the single entry point the chat service calls. It owns the
hallucination-prevention decision using two thresholds (RAG_MIN_THRESHOLD,
RAG_SIMILARITY_THRESHOLD — see config.py): below the hard floor, OpenAI
generation is skipped entirely (safety + cost); between the floor and the
confidence threshold, the LLM is still asked to answer but is explicitly
told the context may be only partially relevant and to say so honestly if
nothing actually fits, rather than the backend pre-emptively refusing.
"""

import logging

from app.config import settings
from app.rag.generator import ResponseGenerator
from app.rag.language import detect_language
from app.rag.prompts import get_fallback_message
from app.rag.query_rewriter import QueryRewriter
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
        query_rewriter: QueryRewriter | None = None,
    ):
        self._retriever = retriever or Retriever()
        self._generator = generator or ResponseGenerator()
        self._query_rewriter = query_rewriter or QueryRewriter()

    async def answer(
        self,
        query: str,
        history: list[ChatMessage] | None = None,
        language: Language | None = None,
    ) -> RAGAnswer:
        resolved_language = language or detect_language(query)
        history = history or []

        # Resolve follow-ups ("وماذا عن...") and normalize colloquial
        # phrasing into a clear, standalone form BEFORE searching — this
        # is what lets the bot connect two related questions together.
        # The original `query` (not the rewritten one) is still what gets
        # shown to the generator as "the user's question", so the reply
        # doesn't sound like it's echoing back a robotic reformulation.
        retrieval_query = await self._query_rewriter.rewrite(query, history)
        if retrieval_query != query:
            logger.debug("Query rewritten for retrieval: '%s' -> '%s'", query, retrieval_query)

        retrieval = await self._retriever.retrieve(retrieval_query, language=resolved_language)
        top_score = retrieval.chunks[0].score if retrieval.chunks else 0.0

        # Hard floor: nothing worth even asking the LLM about. Same
        # behavior as before — zero-cost, guaranteed-safe fallback.
        if retrieval.is_empty or top_score < settings.RAG_MIN_THRESHOLD:
            logger.info(
                "Below hard floor (top_score=%.3f < %.2f) — returning fallback, no LLM call.",
                top_score,
                settings.RAG_MIN_THRESHOLD,
            )
            return RAGAnswer(
                answer=get_fallback_message(resolved_language),
                language=resolved_language.value,
                sources=[],
                answered=False,
            )

        # Uncertain zone: between the hard floor and the confidence
        # threshold. We still ask the LLM to answer, but flag it as
        # low-confidence so the prompt instructs it to only use genuinely
        # relevant content and to say so honestly (in its own words) if
        # nothing actually fits — rather than us pre-emptively refusing.
        is_low_confidence = top_score < settings.RAG_SIMILARITY_THRESHOLD

        answer_text = await self._generator.generate(
            query=query,
            context_chunks=retrieval.chunks,
            history=history,
            language=resolved_language,
            low_confidence=is_low_confidence,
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