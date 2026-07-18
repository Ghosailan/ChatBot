from pydantic import BaseModel, Field

from app.schemas.knowledge import Action


class RetrievedChunk(BaseModel):
    content: str
    score: float
    category: str
    source_id: str
    language: str
    actions: list[Action] = Field(default_factory=list)


class RetrievalResult(BaseModel):
    chunks: list[RetrievedChunk]
    is_confident: bool  # True if top score >= RAG_SIMILARITY_THRESHOLD

    @property
    def is_empty(self) -> bool:
        return len(self.chunks) == 0


class RAGAnswer(BaseModel):
    """Final output of the full RAG pipeline (retrieval + generation)."""

    answer: str
    language: str
    sources: list[str]
    answered: bool  # False when the fallback "not available" message was used
    actions: list[Action] = Field(default_factory=list)

