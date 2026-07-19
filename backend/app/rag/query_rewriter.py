"""
Query rewriter — resolves follow-up references and normalizes colloquial
phrasing into a clear, standalone form using recent conversation history,
BEFORE retrieval runs. This is what lets the bot link two related
questions together, and match casual phrasing against formally-worded
FAQ content.

Skipped entirely (zero extra cost/latency) when there's no prior history
— a first message in a fresh conversation has nothing to resolve against.
"""

import logging

from openai import AsyncOpenAI, OpenAIError

from app.config import settings
from app.schemas.chat import ChatMessage, MessageRole

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """أنت أداة داخلية لإعادة صياغة الأسئلة في نظام دعم عملاء شركة ZERO. مهمتك الوحيدة تحويل سؤال المستخدم الأخير إلى صيغة واضحة ومستقلة وكاملة، مناسبة للبحث في قاعدة معرفة الشركة، بالاستفادة من سياق المحادثة السابقة.

القواعد:
1. لو السؤال يشير إلى حاجة ذُكرت في المحادثة السابقة (مثل "وماذا عن..."، "وهو؟"، "وده؟"، "نفس الشيء بالنسبة لـ...")، استبدل الإشارة بالمعنى الكامل المفهوم من السياق.
2. لو السؤال بصيغة عامية أو مختصرة، أعد صياغته بلغة واضحة ومباشرة، بدون تغيير المعنى أو إضافة أي معلومة جديدة لم يذكرها المستخدم.
3. لو السؤال مستقل وواضح بالفعل، أرجعه كما هو تقريبًا بدون تغيير جوهري.
4. لا تُجب على السؤال أبدًا مهما كان. مهمتك فقط إعادة الصياغة.
5. أرجع النص المعاد صياغته فقط، بدون أي شرح أو مقدمات أو علامات تنصيص."""


class QueryRewriter:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._client = AsyncOpenAI(api_key=api_key or settings.OPENAI_API_KEY)
        self._model = model or settings.OPENAI_CHAT_MODEL

    async def rewrite(self, query: str, history: list[ChatMessage]) -> str:
        if not history:
            # Nothing to resolve against — skip the extra API call entirely.
            return query

        history_text = "\n".join(
            f"{'المستخدم' if m.role == MessageRole.USER else 'المساعد'}: {m.content}"
            for m in history[-4:]
        )
        user_content = f"سياق المحادثة السابقة:\n{history_text}\n\nسؤال المستخدم الأخير:\n{query}"

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": _SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.0,
                max_tokens=120,
            )
            rewritten = (response.choices[0].message.content or "").strip()
            return rewritten or query
        except OpenAIError as exc:
            logger.warning("Query rewriting failed, falling back to raw query: %s", exc)
            return query


_query_rewriter_instance: QueryRewriter | None = None


def get_query_rewriter() -> QueryRewriter:
    global _query_rewriter_instance
    if _query_rewriter_instance is None:
        _query_rewriter_instance = QueryRewriter()
    return _query_rewriter_instance