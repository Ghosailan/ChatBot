"""
Centralized application configuration.

All environment-dependent values are defined here and loaded from a `.env`
file (see .env.example). Nothing else in the codebase should call
`os.environ` directly — always import `settings` from this module.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App metadata ---
    APP_NAME: str = "ZERO Support Chatbot API"
    APP_ENV: Literal["development", "production", "test"] = "development"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    # --- CORS ---
    # Comma-separated list of allowed origins in the .env file,
    # e.g. CORS_ORIGINS=http://localhost:3000,https://zero-events.com
    CORS_ORIGINS: str = "http://localhost:3000"

    # --- OpenAI ---
    OPENAI_API_KEY: str = ""
    # Configurable per requirement #2: default gpt-4o-mini, but changeable
    # via env var without any code changes.
    OPENAI_CHAT_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    # Vector dimension for the configured embedding model. Must match if you
    # change OPENAI_EMBEDDING_MODEL (text-embedding-3-small=1536,
    # text-embedding-3-large=3072, text-embedding-ada-002=1536).
    OPENAI_EMBEDDING_DIMENSIONS: int = 1536
    OPENAI_TEMPERATURE: float = 0.2
    OPENAI_MAX_TOKENS: int = 600


    # --- Qdrant ---
    # Set to ":memory:" for a zero-setup embedded instance (dev/testing only,
    # not persisted). Set to a real URL (e.g. http://localhost:6333, or a
    # Docker service / Qdrant Cloud URL) for anything persistent.
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""  # empty for local/self-hosted, set for Qdrant Cloud
    QDRANT_COLLECTION_NAME: str = "zero_knowledge_base"

    # --- RAG behavior ---
    RAG_TOP_K: int = 4
    # Minimum cosine similarity score required to attempt an answer.
    # Below this, the bot returns the "information not available" fallback.
    RAG_SIMILARITY_THRESHOLD: float = 0.55
    # Hard floor BELOW which we never even call the LLM — protects against
    # cost waste and hallucination risk on clearly off-topic queries.
    # Between this and RAG_SIMILARITY_THRESHOLD is an "uncertain zone":
    # the LLM is still asked to answer, but with an added instruction to
    # only use genuinely relevant retrieved content and to honestly say
    # so (in its own words) if nothing actually answers the question,
    # rather than us pre-emptively refusing. This mirrors how a more
    # flexible agent would use judgment on borderline matches, without
    # the complexity/cost of a full iterative agent loop.
    RAG_MIN_THRESHOLD: float = 0.25

    # --- Default / primary language ---
    # Arabic-first per requirement #3. English support is designed in but
    # not required to be complete for MVP.
    DEFAULT_LANGUAGE: Literal["ar", "en"] = "ar"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor so the .env file is only parsed once."""
    return Settings()


settings = get_settings()