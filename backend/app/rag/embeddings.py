"""
OpenAI embeddings wrapper.

Single place that talks to the OpenAI embeddings endpoint. The model is
configurable via OPENAI_EMBEDDING_MODEL (see config.py) — swapping models
requires no code change, only re-ingestion (since different models produce
different vector spaces/dimensions).
"""

import logging

from openai import AsyncOpenAI, OpenAIError

from app.config import settings
from app.core.exceptions import ZeroChatbotError

logger = logging.getLogger(__name__)


class EmbeddingError(ZeroChatbotError):
    def __init__(self, message: str = "Failed to generate embeddings."):
        super().__init__(message, status_code=502, error_code="embedding_failed")


class EmbeddingService:
    """Thin async wrapper around OpenAI's embeddings API with batching."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._client = AsyncOpenAI(api_key=api_key or settings.OPENAI_API_KEY)
        self._model = model or settings.OPENAI_EMBEDDING_MODEL

    async def embed_text(self, text: str) -> list[float]:
        """Embed a single string. Used at query time."""
        results = await self.embed_batch([text])
        return results[0]

    async def embed_batch(self, texts: list[str], batch_size: int = 100) -> list[list[float]]:
        """
        Embed a list of strings, batching requests to stay within API limits.
        Used during ingestion for many FAQ entries / document chunks at once.
        """
        if not texts:
            return []

        all_embeddings: list[list[float]] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            try:
                response = await self._client.embeddings.create(
                    model=self._model,
                    input=batch,
                )
            except OpenAIError as exc:
                logger.error("OpenAI embedding request failed: %s", exc)
                raise EmbeddingError(f"OpenAI embedding request failed: {exc}") from exc

            # Preserve input order (API returns embeddings in request order)
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)
            logger.debug("Embedded batch of %d texts (model=%s)", len(batch), self._model)

        return all_embeddings
