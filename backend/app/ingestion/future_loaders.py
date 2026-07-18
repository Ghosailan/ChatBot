"""
Placeholder loaders for future knowledge sources.

Not implemented in the MVP — these exist so the architecture and imports
are ready. Each will parse its source format, chunk long text (see a future
app/rag/chunking.py), and return normalized Documents, matching the same
contract as FAQLoader.
"""

from app.ingestion.base_loader import DocumentLoader
from app.schemas.knowledge import Document


class PDFLoader(DocumentLoader):
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> list[Document]:
        raise NotImplementedError("PDF ingestion is planned for a future phase.")


class DocxLoader(DocumentLoader):
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self) -> list[Document]:
        raise NotImplementedError("DOCX ingestion is planned for a future phase.")


class WebLoader(DocumentLoader):
    def __init__(self, url: str):
        self.url = url

    def load(self) -> list[Document]:
        raise NotImplementedError("Website ingestion is planned for a future phase.")
