"""
Response generator — the write-path of the RAG pipeline.

Wraps the OpenAI chat completions API. Receives the retrieved context,
conversation history, and the current question, and produces the final
grounded answer. The chat model is fully configurable via
OPENAI_CHAT_MODEL (see config.py) with no code changes required to switch
models.
"""

import logging

from openai import AsyncOpenAI, OpenAIError

from app.config import settings
from app.core.exceptions import LLMGenerationError
from app.rag.prompts import format_context_block, get_system_prompt
from app.schemas.chat import ChatMessage, MessageRole
from app.schemas.knowledge import Language
from app.schemas.rag import RetrievedChunk

logger = logging.getLogger(__name__)


class ResponseGenerator:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ):
        self._client = AsyncOpenAI(api_key=api_key or settings.OPENAI_API_KEY)
        self._model = model or settings.OPENAI_CHAT_MODEL
        self._temperature = temperature if temperature is not None else settings.OPENAI_TEMPERATURE
        self._max_tokens = max_tokens or settings.OPENAI_MAX_TOKENS

    async def generate(
        self,
        query: str,
        context_chunks: list[RetrievedChunk],
        history: list[ChatMessage],
        language: Language,
    ) -> str:
        """
        Build the full message list (system+context, history, query) and
        call OpenAI. Only called when the retriever is confident enough
        that grounded context exists — callers are responsible for the
        fallback path (see rag/pipeline.py) so this function never has to
        guess whether it should answer.
        """
        system_content = f"{get_system_prompt(language)}\n\n{format_context_block(context_chunks, language)}"

        messages: list[dict] = [{"role": "system", "content": system_content}]

        for turn in history:
            if turn.role == MessageRole.SYSTEM:
                continue
            messages.append({"role": turn.role.value, "content": turn.content})

        messages.append({"role": "user", "content": query})

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=self._temperature,
                max_tokens=self._max_tokens,
            )
        except OpenAIError as exc:
            logger.error("OpenAI chat completion failed: %s", exc)
            raise LLMGenerationError(f"OpenAI chat completion failed: {exc}") from exc

        answer = (response.choices[0].message.content or "").strip()
        if not answer:
            logger.warning("OpenAI returned an empty completion for model=%s", self._model)
            raise LLMGenerationError("Received an empty response from the language model.")

        return answer
