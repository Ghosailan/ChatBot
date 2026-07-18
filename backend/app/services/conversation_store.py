"""
Conversation storage.

`ConversationStore` is the abstract interface the rest of the app depends
on. `InMemoryConversationStore` is the MVP implementation (process memory,
not persisted across restarts). When PostgreSQL is reintroduced, a
`PostgresConversationStore` implementing the same interface can be dropped
in via dependency injection with no changes to callers.
"""

import logging
from abc import ABC, abstractmethod

from app.schemas.chat import ChatMessage, ChatSession, Language

logger = logging.getLogger(__name__)


class ConversationStore(ABC):
    @abstractmethod
    async def create_session(self, language: Language = Language.AR) -> ChatSession:
        ...

    @abstractmethod
    async def get_session(self, session_id: str) -> ChatSession | None:
        ...

    @abstractmethod
    async def append_message(self, session_id: str, message: ChatMessage) -> ChatSession:
        ...

    @abstractmethod
    async def delete_session(self, session_id: str) -> None:
        ...


class SessionNotFoundError(Exception):
    def __init__(self, session_id: str):
        super().__init__(f"Session '{session_id}' not found.")
        self.session_id = session_id


class InMemoryConversationStore(ConversationStore):
    """
    Simple dict-backed store, sufficient for MVP / single-instance deployment.

    Not thread-safe across multiple worker processes and not persisted —
    acceptable for MVP per the agreed scope (PostgreSQL deferred to Phase 2-future).
    """

    def __init__(self) -> None:
        self._sessions: dict[str, ChatSession] = {}

    async def create_session(self, language: Language = Language.AR) -> ChatSession:
        session = ChatSession(language=language)
        self._sessions[session.id] = session
        logger.debug("Created session %s (language=%s)", session.id, language)
        return session

    async def get_session(self, session_id: str) -> ChatSession | None:
        return self._sessions.get(session_id)

    async def append_message(self, session_id: str, message: ChatMessage) -> ChatSession:
        session = self._sessions.get(session_id)
        if session is None:
            raise SessionNotFoundError(session_id)
        session.add_message(message)
        return session

    async def delete_session(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)


# Module-level singleton used by the API layer via FastAPI dependency injection.
# See app/api/deps.py for the get_conversation_store() provider.
_conversation_store_instance = InMemoryConversationStore()


def get_conversation_store_instance() -> ConversationStore:
    return _conversation_store_instance
