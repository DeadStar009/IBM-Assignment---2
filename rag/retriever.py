"""Retriever utility for querying the FAISS vector store."""

import logging
from typing import Dict, List, Set

from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings

from config import EMBEDDING_MODEL, OLLAMA_BASE_URL, RAG_VECTOR_STORE_DIR, RETRIEVER_K
from rag.build_index import index_exists, build_index

logger = logging.getLogger(__name__)

_vector_store: FAISS = None

DEPARTMENT_SOURCES: Dict[str, Set[str]] = {
    "Sales": {"pricing_guide.txt", "faq.txt"},
    "Technical": {"technical_manual.txt", "faq.txt"},
    "Billing": {"company_policy.txt", "faq.txt"},
    "Account": {"faq.txt", "company_policy.txt"},
}


def get_vector_store() -> FAISS:
    """Return a singleton FAISS vector store, building it if necessary."""
    global _vector_store
    if _vector_store is None:
        if not index_exists():
            logger.info("No index found. Building one now...")
            build_index()
        embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)
        _vector_store = FAISS.load_local(
            str(RAG_VECTOR_STORE_DIR),
            embeddings=embeddings,
            allow_dangerous_deserialization=True,
        )
        logger.info("Vector store loaded.")
    return _vector_store


def retrieve_documents(query: str, department: str = "", k: int = None) -> List[str]:
    """Retrieve the top-k relevant document chunks for the given query.

    If a department is specified, only documents from relevant sources are returned
    by fetching extra candidates and post-filtering by metadata source.
    """
    k = k or RETRIEVER_K
    vector_store = get_vector_store()
    allowed_sources = DEPARTMENT_SOURCES.get(department)

    if allowed_sources:
        fetch_k = k * 4
        all_docs = vector_store.similarity_search(query, k=fetch_k)
        filtered = [d for d in all_docs if d.metadata.get("source") in allowed_sources]
        docs = filtered[:k]
        logger.info(
            "Department-filtered retrieval (%s): fetched %d, filtered to %d docs.",
            department,
            len(all_docs),
            len(docs),
        )
    else:
        docs = vector_store.similarity_search(query, k=k)
        logger.info("Unfiltered retrieval returning %d docs.", len(docs))

    results = [doc.page_content for doc in docs]
    return results


def retrieve_context(query: str, department: str = "", k: int = None) -> str:
    """Retrieve relevant documents and join them into a single context string."""
    docs = retrieve_documents(query, department=department, k=k)
    context = "\n".join(docs)
    return context
