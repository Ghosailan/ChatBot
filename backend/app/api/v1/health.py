from fastapi import APIRouter

from app.config import settings
from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Basic liveness/readiness check.

    Phase 3 will extend this to also verify Qdrant connectivity once the
    vector store client exists.
    """
    return HealthResponse(
        status="ok",
        app_name=settings.APP_NAME,
        environment=settings.APP_ENV,
        openai_model=settings.OPENAI_CHAT_MODEL,
    )
