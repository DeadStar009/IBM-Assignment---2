"""Node: rag — retrieves relevant documents from the vector store."""

import logging
from typing import Any, Dict

from langchain_core.messages import AIMessage

from state import SupportState
from rag.retriever import retrieve_context, retrieve_documents

logger = logging.getLogger(__name__)


def rag_node(state: SupportState) -> Dict[str, Any]:
    """Retrieve relevant documents from the FAISS vector store based on the query.

    Returns a partial state update with retrieved_documents and retrieved_context.
    """
    query = state.get("query", "")
    department = state.get("department", "")
    logger.info("RAG retrieval for department=%s, query=%s", department, query)

    docs = retrieve_documents(query, department=department)
    context = "\n".join(docs)

    logger.info("Retrieved %d document(s).", len(docs))
    logger.info("Retrieved context:\n%s", "\n".join(docs))

    return {
        "retrieved_documents": docs,
        "retrieved_context": context,
        "retrieved_doc_count": len(docs),
        "workflow_path": state.get("workflow_path", []) + ["rag"],
        "messages": [AIMessage(content=f"[RAG] Retrieved {len(docs)} documents for {department} department")],
    }
