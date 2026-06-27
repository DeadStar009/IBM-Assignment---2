"""Utility helper functions."""

import logging
from typing import Any, Dict

from state import SupportState

logger = logging.getLogger(__name__)


def build_initial_state(
    customer_id: str,
    customer_name: str,
    query: str,
) -> Dict[str, Any]:
    """Construct an initial SupportState dictionary with defaults."""
    return {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "query": query,
        "intent": "",
        "department": "",
        "classification_confidence": 0.0,
        "retrieved_documents": [],
        "retrieved_context": "",
        "retrieved_doc_count": 0,
        "previous_issue": "",
        "conversation_history": "",
        "requires_approval": False,
        "approval_status": "not_required",
        "agent_response": "",
        "final_response": "",
        "workflow_path": [],
        "messages": [],
    }
