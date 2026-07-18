"""
Ingestion script: FAQ knowledge base -> OpenAI embeddings -> Qdrant.

Run this whenever the FAQ JSON file changes, or once to initialize the
collection for the first time.

Usage:
    cd backend
    python -m scripts.ingest_faq
    # or with a custom FAQ file:
    python -m scripts.ingest_faq --file data/knowledge_base/zero_faq_ar.json
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from app.config import settings
from app.core.logging import configure_logging
from app.ingestion.faq_loader import DEFAULT_FAQ_PATH, FAQLoader
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore

configure_logging()
logger = logging.getLogger("ingest_faq")


async def run_ingestion(faq_path: Path) -> None:
    if not settings.OPENAI_API_KEY:
        logger.error("OPENAI_API_KEY is not set. Aborting ingestion.")
        sys.exit(1)

    logger.info("Loading FAQ entries from %s", faq_path)
    loader = FAQLoader(file_path=faq_path)
    documents = loader.load()

    if not documents:
        logger.warning("No documents produced by the loader. Nothing to ingest.")
        return

    logger.info("Generating embeddings for %d documents (model=%s)...", len(documents), settings.OPENAI_EMBEDDING_MODEL)
    embedding_service = EmbeddingService()
    texts = [doc.content for doc in documents]
    embeddings = await embedding_service.embed_batch(texts)

    logger.info("Connecting to Qdrant at %s", settings.QDRANT_URL)
    vector_store = VectorStore()
    vector_store.ensure_collection()

    count = vector_store.upsert_documents(documents, embeddings)
    total_in_collection = vector_store.count()

    logger.info("Ingestion complete: upserted %d points. Collection now has %d total points.", count, total_in_collection)

    # Small summary breakdown by language/category for a quick sanity check.
    by_language: dict[str, int] = {}
    by_category: dict[str, int] = {}
    for doc in documents:
        by_language[doc.language.value] = by_language.get(doc.language.value, 0) + 1
        by_category[doc.category] = by_category.get(doc.category, 0) + 1

    logger.info("By language: %s", by_language)
    logger.info("By category: %s", by_category)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest the ZERO FAQ knowledge base into Qdrant.")
    parser.add_argument(
        "--file",
        type=str,
        default=str(DEFAULT_FAQ_PATH),
        help="Path to the FAQ JSON file to ingest.",
    )
    args = parser.parse_args()

    asyncio.run(run_ingestion(Path(args.file)))


if __name__ == "__main__":
    main()
