"""
FAQ loader — the first concrete implementation of DocumentLoader.

Reads the structured FAQ JSON file and produces one Document per available
language per entry (Arabic now; English automatically included too if/when
question_en/answer_en are filled in, with no code changes needed).
"""

import json
import logging
from pathlib import Path

from app.ingestion.base_loader import DocumentLoader
from app.schemas.knowledge import Document, FAQEntry, Language, SourceType

logger = logging.getLogger(__name__)

DEFAULT_FAQ_PATH = Path(__file__).resolve().parents[2] / "data" / "knowledge_base" / "zero_faq_ar.json"


class FAQLoader(DocumentLoader):
    def __init__(self, file_path: str | Path = DEFAULT_FAQ_PATH):
        self.file_path = Path(file_path)

    def load(self) -> list[Document]:
        if not self.file_path.exists():
            raise FileNotFoundError(f"FAQ knowledge base file not found: {self.file_path}")

        with open(self.file_path, encoding="utf-8") as f:
            raw_entries = json.load(f)

        entries = [FAQEntry(**entry) for entry in raw_entries]
        documents: list[Document] = []

        for entry in entries:
            # Arabic document (always present — this is the primary source language)
            documents.append(
                Document(
                    id=f"{entry.id}_ar",
                    content=self._format_content(entry.question_ar, entry.answer_ar),
                    language=Language.AR,
                    category=entry.category,
                    source_type=SourceType.FAQ,
                    source_id=entry.id,
                    tags=entry.tags,
                    actions=entry.actions,
                )
            )

            # English document — only created if translated content is present.
            # This is what makes "ready for English later" true: adding
            # question_en/answer_en to the JSON is enough, no code changes.
            if entry.question_en and entry.answer_en:
                documents.append(
                    Document(
                        id=f"{entry.id}_en",
                        content=self._format_content(entry.question_en, entry.answer_en),
                        language=Language.EN,
                        category=entry.category,
                        source_type=SourceType.FAQ,
                        source_id=entry.id,
                        tags=entry.tags,
                        actions=entry.actions,
                    )
                )

        logger.info("FAQLoader produced %d documents from %d FAQ entries", len(documents), len(entries))
        return documents

    @staticmethod
    def _format_content(question: str, answer: str) -> str:
        """
        Embed both Q and A in the chunk content so retrieval matches on
        question phrasing while the model still receives the answer as
        grounding context.
        """
        return f"Q: {question}\nA: {answer}"
