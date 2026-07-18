"""
FastAPI dependency providers.

Centralizing `Depends(...)` providers here means endpoints never construct
services directly, which makes swapping implementations (e.g. in-memory ->
Postgres conversation store) a one-line change.
"""

from app.rag.pipeline import RAGService, get_rag_service
from app.services.chat_service import ChatService
from app.services.conversation_store import ConversationStore, get_conversation_store_instance


def get_conversation_store() -> ConversationStore:
    return get_conversation_store_instance()


def get_rag_service_dep() -> RAGService:
    return get_rag_service()


def get_chat_service() -> ChatService:
    return ChatService(
        conversation_store=get_conversation_store(),
        rag_service=get_rag_service_dep(),
    )

