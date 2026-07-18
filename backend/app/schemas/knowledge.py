"""
Knowledge base schemas.

`FAQEntry` is the raw structured format for the initial Arabic FAQ source.
`Document` is the normalized intermediate format that ALL knowledge sources
(FAQ now, PDF/DOCX/web later) get converted into before chunking/embedding.
Keeping this normalization boundary is what lets us add new source types
in the future without touching the RAG pipeline itself.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class SourceType(str, Enum):
    FAQ = "faq"
    PDF = "pdf"
    DOCX = "docx"
    WEB = "web"
    MANUAL = "manual"


class Language(str, Enum):
    AR = "ar"
    EN = "en"


class ActionType(str, Enum):
    PHONE = "phone"
    LINK = "link"


class Action(BaseModel):
    """
    A structured call-to-action attached to an FAQ entry (e.g. a phone
    number to call, or a link to a form). Surfaced as-is in the chat API
    response so the frontend can render a tappable button — never passed
    through the LLM, so there's no risk of it being paraphrased, dropped,
    or hallucinated.
    """

    type: ActionType
    label: str
    value: Optional[str] = None  # for type=phone
    url: Optional[str] = None  # for type=link


class FAQEntry(BaseModel):
    """Raw shape of one entry in zero_faq_ar.json (and future _en.json)."""

    id: str
    category: str
    question_ar: str
    answer_ar: str
    question_en: Optional[str] = None
    answer_en: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)


class Document(BaseModel):
    """
    Normalized, source-agnostic unit that goes into the vector store.

    One FAQEntry currently produces one Document per available language
    (see ingestion/faq_loader.py). Future PDF/DOCX loaders will produce
    many Documents per file (one per chunk).
    """

    id: str
    content: str
    language: Language
    category: str
    source_type: SourceType
    source_id: str  # e.g. the FAQEntry.id or a file name/page reference
    tags: list[str] = Field(default_factory=list)
    actions: list[Action] = Field(default_factory=list)
    extra_metadata: dict = Field(default_factory=dict)

    def to_qdrant_payload(self) -> dict:
        """Flattened dict stored alongside the vector in Qdrant."""
        return {
            "content": self.content,
            "language": self.language.value,
            "category": self.category,
            "source_type": self.source_type.value,
            "source_id": self.source_id,
            "tags": self.tags,
            "actions": [action.model_dump(exclude_none=True) for action in self.actions],
            **self.extra_metadata,
        }


class KnowledgeSourceStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class KnowledgeSourceInfo(BaseModel):
    """
    Lightweight in-memory record describing an ingested source.
    Placeholder for what will later be a PostgreSQL-backed table
    (see knowledge_sources in the DB design) once Phase 2-future adds it.
    """

    id: str
    source_type: SourceType
    title: str
    status: KnowledgeSourceStatus = KnowledgeSourceStatus.PENDING
    chunk_count: int = 0
