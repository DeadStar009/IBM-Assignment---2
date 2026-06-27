"""Node: save_memory — persists the interaction to the customer memory database."""

import logging
from typing import Any, Dict

from langchain_core.messages import AIMessage

from state import SupportState
from utils.database import save_customer_memory

logger = logging.getLogger(__name__)


def save_memory(state: SupportState) -> Dict[str, Any]:
    """Save the current interaction to the customer_memory table in SQLite.

    Returns an empty dict (no state changes needed).
    """
    customer_id = state.get("customer_id", "")
    customer_name = state.get("customer_name", "")
    query = state.get("query", "")
    department = state.get("department", "")
    final_response = state.get("final_response", "")

    logger.info("Saving memory for customer %s (%s).", customer_id, customer_name)

    save_customer_memory(
        customer_id=customer_id,
        customer_name=customer_name,
        query=query,
        department=department,
        response=final_response,
    )

    logger.info("Memory saved successfully.")
    return {
        "workflow_path": state.get("workflow_path", []) + ["save_memory"],
        "messages": [AIMessage(content=f"[Memory] Saved interaction for {customer_id}")],
    }
