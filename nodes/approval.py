"""Nodes: approval_router and human_approval — handle human-in-the-loop approvals."""

import logging
from typing import Any, Dict, Literal

from langchain_core.messages import AIMessage

from state import SupportState
from utils.constants import HIGH_RISK_INTENTS

logger = logging.getLogger(__name__)


def approval_router(state: SupportState) -> Literal["approval", "skip"]:
    """Decide whether human approval is required based on the intent.

    High-risk intents trigger the human_approval node.

    Returns the edge label to follow.
    """
    intent = state.get("intent", "")
    if intent in HIGH_RISK_INTENTS:
        logger.info("Intent '%s' requires human approval.", intent)
        return "approval"
    logger.info("Intent '%s' does not require approval.", intent)
    return "skip"


def human_approval(state: SupportState) -> Dict[str, Any]:
    """Prompt a human operator to approve or reject a high-risk action.

    Reads console input and updates approval_status accordingly.

    Returns a partial state update with requires_approval and approval_status.
    """
    query = state.get("query", "")
    intent = state.get("intent", "")
    agent_response = state.get("agent_response", "")
    department = state.get("department", "")

    print("\n" + "=" * 60)
    print("HUMAN APPROVAL REQUIRED")
    print("=" * 60)
    print(f"Customer ID: {state.get('customer_id', 'N/A')}")
    print(f"Department:  {department}")
    print(f"Intent:      {intent}")
    print(f"Query:       {query}")
    print(f"Agent response: {agent_response}")
    print("-" * 60)

    while True:
        choice = input("Approve request? (yes/no): ").strip().lower()
        if choice in ("yes", "y"):
            status = "approved"
            break
        elif choice in ("no", "n"):
            status = "rejected"
            break
        else:
            print("Please enter 'yes' or 'no'.")

    logger.info("Human approval decision: %s", status)
    print("=" * 60 + "\n")

    return {
        "requires_approval": True,
        "approval_status": status,
        "workflow_path": state.get("workflow_path", []) + ["human_approval"],
        "messages": [AIMessage(content=f"[Human Approval] Request {status}")],
    }
