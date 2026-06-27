"""Node: memory_recall — retrieves the customer's last issue and returns it."""

import logging
from typing import Any, Dict

from langchain_core.messages import AIMessage

from state import SupportState
from utils.database import get_latest_issue

logger = logging.getLogger(__name__)


def memory_recall(state: SupportState) -> Dict[str, Any]:
    """Recall the customer's most recent previous issue from the database.

    Returns a partial state update with previous_issue and agent_response set.
    """
    customer_id = state.get("customer_id", "")
    logger.info("Recalling last issue for customer %s.", customer_id)

    issue = get_latest_issue(customer_id)
    if issue:
        previous = issue
        response = f"Your previous support issue was: {issue}"
        logger.info("Previous issue found: %s", issue)
    else:
        previous = ""
        response = "No previous issues found for your account."
        logger.info("No previous issues found.")

    return {
        "previous_issue": previous,
        "agent_response": response,
        "department": "Memory",
        "intent": "memory_recall",
        "workflow_path": state.get("workflow_path", []) + ["memory_recall"],
        "messages": [AIMessage(content=f"[Memory Recall] {response}")],
    }
