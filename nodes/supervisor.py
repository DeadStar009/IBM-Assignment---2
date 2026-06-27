"""Node: supervisor — validates the response and produces the final output.

Rule-based only — no LLM call.
"""

import logging
from typing import Any, Dict

from langchain_core.messages import AIMessage

from state import SupportState

logger = logging.getLogger(__name__)


def supervisor(state: SupportState) -> Dict[str, Any]:
    """Validate the agent response and produce the final customer-facing reply.

    Uses rule-based logic only:
    - Approved: prepends approval notice to the agent response.
    - Rejected: returns a canned message about further review.
    - Not required: passes through the agent response unchanged.

    Returns a partial state update with final_response set.
    """
    approval_status = state.get("approval_status", "not_required")
    response = state.get("agent_response", "")

    if approval_status == "approved":
        final_response = (
            "Your request has been approved for processing. "
            + response
        )
    elif approval_status == "rejected":
        final_response = (
            "Your request requires additional review by our support team. "
            "A representative will contact you within 48 hours."
        )
    else:
        final_response = response

    logger.info("Supervisor validated response (approval_status=%s).", approval_status)

    return {
        "final_response": final_response,
        "workflow_path": state.get("workflow_path", []) + ["supervisor"],
        "messages": [AIMessage(content=f"[Supervisor] {final_response}")],
    }
