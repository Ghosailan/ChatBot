"""
Chat API endpoints.

POST /api/v1/chat/message is the single endpoint the frontend widget needs
for the MVP: send a message (optionally with a session_id to continue an
existing conversation), get back the grounded answer.
"""

import logging

from fastapi import APIRouter, Depends

from app.api.deps import get_chat_service
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.chat_service import ChatService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/message", response_model=ChatMessageResponse)
async def send_chat_message(
    request: ChatMessageRequest,
    chat_service: ChatService = Depends(get_chat_service),
) -> ChatMessageResponse:
    """
    Send a user message and receive the chatbot's grounded response.

    - If `session_id` is omitted or unknown, a new session is created and
      returned in the response so the frontend can reuse it for subsequent
      turns.
    - If `language` is omitted, it is auto-detected from the message text.
    - `answered=false` in the response indicates the fallback "information
      not available" message was returned instead of an LLM-generated answer.
    """
    return await chat_service.send_message(
        message=request.message,
        session_id=request.session_id,
        language=request.language,
    )
