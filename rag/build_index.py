"""Build and persist a FAISS vector index from the document files."""

import logging
from pathlib import Path
from typing import List

from langchain_community.docstore.document import Document
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

from config import (
    EMBEDDING_MODEL,
    OLLAMA_BASE_URL,
    COMPANY_POLICY_PATH,
    PRICING_GUIDE_PATH,
    TECHNICAL_MANUAL_PATH,
    FAQ_PATH,
    RAG_VECTOR_STORE_DIR,
)

logger = logging.getLogger(__name__)


def load_documents() -> List[Document]:
    """Read all text documents from the docs directory and return Document objects."""
    doc_paths: List[Path] = [
        COMPANY_POLICY_PATH,
        PRICING_GUIDE_PATH,
        TECHNICAL_MANUAL_PATH,
        FAQ_PATH,
    ]

    docs: List[Document] = []
    for path in doc_paths:
        if path.exists():
            text = path.read_text(encoding="utf-8")
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            for line in lines:
                docs.append(Document(page_content=line, metadata={"source": path.name}))
            logger.info("Loaded %d chunks from %s", len(lines), path.name)
        else:
            logger.warning("Document not found: %s", path)
    return docs


def build_vector_store(documents: List[Document]) -> FAISS:
    """Create a FAISS vector store from the provided documents using Ollama embeddings."""
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)
    vector_store = FAISS.from_documents(documents, embeddings)
    return vector_store


def persist_vector_store(vector_store: FAISS) -> None:
    """Save the vector store to disk."""
    RAG_VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(RAG_VECTOR_STORE_DIR))
    logger.info("Vector store persisted to %s", RAG_VECTOR_STORE_DIR)


def load_vector_store() -> FAISS:
    """Load a previously persisted vector store from disk."""
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)
    vector_store = FAISS.load_local(
        str(RAG_VECTOR_STORE_DIR),
        embeddings=embeddings,
        allow_dangerous_deserialization=True,
    )
    logger.info("Vector store loaded from %s", RAG_VECTOR_STORE_DIR)
    return vector_store


def index_exists() -> bool:
    """Check if a persisted vector store already exists."""
    index_file = RAG_VECTOR_STORE_DIR / "index.faiss"
    return index_file.exists()


def build_index() -> None:
    """Main entry point: load documents, build FAISS index, and persist."""
    logger.info("Building FAISS vector index...")
    docs = load_documents()
    if not docs:
        logger.warning("No documents found. Index will be empty.")
    vector_store = build_vector_store(docs)
    persist_vector_store(vector_store)
    logger.info("Index built successfully with %d documents.", len(docs))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build_index()
