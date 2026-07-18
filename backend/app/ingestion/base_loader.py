"""
Base interface for knowledge source loaders.

Every loader (FAQ now; PDF/DOCX/web later) implements `load()` and returns
a list of normalized `Document` objects. This is the extension point
mentioned in the architecture: adding a new source type means adding a new
loader class here, not touching the RAG pipeline.
"""

from abc import ABC, abstractmethod

from app.schemas.knowledge import Document


class DocumentLoader(ABC):
    @abstractmethod
    def load(self) -> list[Document]:
        """Return normalized Documents ready for embedding."""
        ...
