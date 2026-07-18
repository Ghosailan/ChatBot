"""
Lightweight language detection.

Used to decide which language's FAQ chunks to prioritize when retrieving,
and to pick the response language. Falls back to DEFAULT_LANGUAGE (Arabic)
on short/ambiguous input rather than raising, since chat messages are often
very short (e.g. "أهلا" or "hi").
"""

import logging

from langdetect import DetectorFactory, LangDetectException, detect

from app.config import settings
from app.schemas.knowledge import Language

# Make detection deterministic across runs (langdetect is otherwise seeded randomly)
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

_MIN_CHARS_FOR_DETECTION = 3


def detect_language(text: str) -> Language:
    text = text.strip()
    if len(text) < _MIN_CHARS_FOR_DETECTION:
        return settings.DEFAULT_LANGUAGE  # type: ignore[return-value]

    try:
        code = detect(text)
    except LangDetectException:
        logger.debug("Language detection failed for text of length %d; using default.", len(text))
        return settings.DEFAULT_LANGUAGE  # type: ignore[return-value]

    if code == "ar":
        return Language.AR
    if code == "en":
        return Language.EN

    # Any other detected language: fall back to default rather than guessing.
    return settings.DEFAULT_LANGUAGE  # type: ignore[return-value]
