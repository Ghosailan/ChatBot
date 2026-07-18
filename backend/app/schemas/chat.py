"""
Chat/conversation schemas.

These are used by the ConversationStore (in-memory now, DB-backed later)
and will be reused as-is by the /api/v1/chat endpoints in Phase 3.
"""

import uuid
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.knowledge import Action, Language


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    role: MessageRole
    content: str
    language: Language | None = None
    # IDs of the knowledge chunks used to ground this answer (assistant messages only)
    retrieved_source_ids: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatSession(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    language: Language = Language.AR
    messages: list[ChatMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def add_message(self, message: ChatMessage) -> None:
        self.messages.append(message)
        self.updated_at = datetime.now(timezone.utc)

    def recent_history(self, max_turns: int = 6) -> list[ChatMessage]:
        """Last N messages, used as conversation context for the LLM prompt."""
        return self.messages[-max_turns:]


# --- API request/response shapes (used by chat endpoints in the next phase) ---


class ChatMessageRequest(BaseModel):
    session_id: str | None = None
    message: str
    language: Language | None = None  # if omitted, auto-detected server-side


class ChatMessageResponse(BaseModel):
    session_id: str
    answer: str
    language: Language
    sources: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    answered: bool = True  # False when the fallback "not available" reply was used
