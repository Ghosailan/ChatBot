"""
Chat service — orchestrates the full user-facing chat flow:
  1. Resolve or create the conversation session
  2. Persist the incoming user message
  3. Run the RAG pipeline (retrieval + generation, with fallback gating)
  4. Persist the assistant's reply
  5. Return the API response shape

This is the only layer the API router talks to — it never touches Qdrant,
OpenAI, or the store internals directly.
"""

import logging

from app.rag.pipeline import RAGService
from app.schemas.chat import ChatMessage, ChatMessageResponse, MessageRole
from app.schemas.knowledge import Language
from app.services.conversation_store import ConversationStore

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self, conversation_store: ConversationStore, rag_service: RAGService):
        self._store = conversation_store
        self._rag_service = rag_service

    async def send_message(
        self,
        message: str,
        session_id: str | None = None,
        language: Language | None = None,
    ) -> ChatMessageResponse:
        session = None
        if session_id:
            session = await self._store.get_session(session_id)

        if session is None:
            session = await self._store.create_session(language=language or Language.AR)
            logger.debug("Created new session %s for chat request", session.id)

        # Conversation context BEFORE adding the current turn, so the model
        # sees prior turns but not a duplicate of the current question.
        history = session.recent_history(max_turns=6)

        result = await self._rag_service.answer(
            query=message,
            history=history,
            language=language or session.language,
        )

        user_message = ChatMessage(role=MessageRole.USER, content=message, language=Language(result.language))
        assistant_message = ChatMessage(
            role=MessageRole.ASSISTANT,
            content=result.answer,
            language=Language(result.language),
            retrieved_source_ids=result.sources,
            actions=result.actions,
        )

        await self._store.append_message(session.id, user_message)
        await self._store.append_message(session.id, assistant_message)

        return ChatMessageResponse(
            session_id=session.id,
            answer=result.answer,
            language=Language(result.language),
            sources=result.sources,
            actions=result.actions,
            answered=result.answered,
        )
