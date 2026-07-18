"""
ZERO Support Chatbot — FastAPI application entrypoint.

Run locally with:
    uvicorn app.main:app --reload --port 8000
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.chat import router as chat_router
from app.api.v1.health import router as health_router
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API for the ZERO company AI customer support chatbot (RAG-based).",
    version="0.1.0-mvp",
    docs_url="/docs",
    redoc_url="/redoc",
)

# --- CORS ---
# Restricted to the configured frontend origin(s); adjust CORS_ORIGINS in .env
# for production domains.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Exception handlers ---
register_exception_handlers(app)

# --- Routers ---
app.include_router(health_router, prefix=settings.API_V1_PREFIX)
app.include_router(chat_router, prefix=settings.API_V1_PREFIX)


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("Starting %s in '%s' mode", settings.APP_NAME, settings.APP_ENV)
    logger.info("OpenAI chat model configured: %s", settings.OPENAI_CHAT_MODEL)
    if not settings.OPENAI_API_KEY:
        logger.warning(
            "OPENAI_API_KEY is not set. Chat generation endpoints will fail until it is configured in .env."
        )


@app.on_event("shutdown")
async def on_shutdown() -> None:
    logger.info("Shutting down %s", settings.APP_NAME)


@app.get("/", tags=["root"])
async def root():
    return {
        "service": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
        "health": f"{settings.API_V1_PREFIX}/health",
    }
