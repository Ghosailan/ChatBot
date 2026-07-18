"""
Application-specific exceptions and their FastAPI exception handlers.

Keeping error handling centralized ensures the API always returns a
consistent JSON error shape:
    { "error": "<short_code>", "message": "<human readable>" }
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class ZeroChatbotError(Exception):
    """Base exception for all application-level errors."""

    def __init__(self, message: str, status_code: int = 500, error_code: str = "internal_error"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class KnowledgeBaseUnavailableError(ZeroChatbotError):
    """Raised when the vector store cannot be reached or queried."""

    def __init__(self, message: str = "Knowledge base is temporarily unavailable."):
        super().__init__(message, status_code=503, error_code="knowledge_base_unavailable")


class LLMGenerationError(ZeroChatbotError):
    """Raised when the OpenAI API call fails or returns an unusable response."""

    def __init__(self, message: str = "Failed to generate a response."):
        super().__init__(message, status_code=502, error_code="llm_generation_failed")


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ZeroChatbotError)
    async def zero_chatbot_exception_handler(request: Request, exc: ZeroChatbotError):
        logger.error("Handled error [%s]: %s", exc.error_code, exc.message)
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.error_code, "message": exc.message},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"error": "internal_error", "message": "An unexpected error occurred."},
        )
