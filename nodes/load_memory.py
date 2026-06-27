"""Node: load_memory — loads customer history from the database."""

import logging
from typing import Any, Dict

from langchain_core.messages import HumanMessage

from state import SupportState
from utils.database import load_customer_history

logger = logging.getLogger(__name__)


def load_memory(state: SupportState) -> Dict[str, Any]:
    """Retrieve the customer's past interaction history and store it in state.

    Returns a partial state update with conversation_history set.
    """
    customer_id = state.get("customer_id", "")
    logger.info("Loading memory for customer %s.", customer_id)

    history = load_customer_history(customer_id)
    if history:
        lines = []
        for record in history:
            lines.append(f"Q: {record['query']}")
            lines.append(f"A: {record['response']}")
        conversation = "\n".join(lines)
        logger.info("Found %d past record(s) for customer %s.", len(history), customer_id)
    else:
        conversation = ""
        logger.info("No past records found for customer %s.", customer_id)

    return {
        "conversation_history": conversation,
        "workflow_path": state.get("workflow_path", []) + ["load_memory"],
        "messages": [HumanMessage(content=state.get("query", ""))],
    }
