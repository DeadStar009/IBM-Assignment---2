"""Node: department_agent — generates a response using the department-specific prompt."""

import logging
import re
from typing import Any, Dict

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage

from state import SupportState
from config import OLLAMA_BASE_URL, CHAT_MODEL
from utils.prompts import (
    SALES_AGENT_PROMPT,
    TECHNICAL_AGENT_PROMPT,
    BILLING_AGENT_PROMPT,
    ACCOUNT_AGENT_PROMPT,
)

logger = logging.getLogger(__name__)

_llm: ChatOllama = None

DEPARTMENT_PROMPTS = {
    "Sales": SALES_AGENT_PROMPT,
    "Technical": TECHNICAL_AGENT_PROMPT,
    "Billing": BILLING_AGENT_PROMPT,
    "Account": ACCOUNT_AGENT_PROMPT,
}


def _get_llm() -> ChatOllama:
    """Return a singleton ChatOllama instance with conservative generation settings."""
    global _llm
    if _llm is None:
        _llm = ChatOllama(
            model=CHAT_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0,
            num_predict=120,
        )
    return _llm


def generate_department_response(state: SupportState) -> Dict[str, Any]:
    """Generate a response for the classified department using the appropriate prompt.

    Uses a single generic function that switches behavior based on state['department'].

    Returns a partial state update with agent_response set.
    """
    query = state.get("query", "")
    department = state.get("department", "")
    context = state.get("retrieved_context", "")
    logger.info("Generating %s department response.", department)

    prompt_template = DEPARTMENT_PROMPTS.get(department)
    if not prompt_template:
        logger.warning("Unknown department '%s'. Using general response.", department)
        return {"agent_response": "I'm sorry, I couldn't determine how to handle your request."}

    prompt = prompt_template.format(query=query, context=context)
    llm = _get_llm()
    response = llm.invoke([HumanMessage(content=prompt)])
    agent_response = response.content.strip()
    logger.info("Department agent response generated (%d chars).", len(agent_response))

    if "http" in agent_response.lower():
        logger.warning("Generated response contains a URL. Verify grounding.")
    if "[link" in agent_response.lower():
        logger.warning("Generated response may contain a hallucinated placeholder link.")

    url_pattern = r"https?://\S+"
    if re.search(url_pattern, agent_response):
        logger.warning("Removing hallucinated URL from response.")
        agent_response = re.sub(url_pattern, "", agent_response)
        if "The requested information is not available" not in agent_response:
            agent_response += (
                "\n\nThe requested information is not available "
                "in the current knowledge base."
            )

    return {
        "agent_response": agent_response,
        "workflow_path": state.get("workflow_path", []) + [f"{department.lower()}_agent"],
        "messages": [AIMessage(content=f"[{department} Agent] {agent_response}")],
    }


def sales_agent(state: SupportState) -> Dict[str, Any]:
    """Sales agent wrapper — delegates to generate_department_response."""
    return generate_department_response(state)


def technical_agent(state: SupportState) -> Dict[str, Any]:
    """Technical agent wrapper — delegates to generate_department_response."""
    return generate_department_response(state)


def billing_agent(state: SupportState) -> Dict[str, Any]:
    """Billing agent wrapper — delegates to generate_department_response."""
    return generate_department_response(state)


def account_agent(state: SupportState) -> Dict[str, Any]:
    """Account agent wrapper — delegates to generate_department_response."""
    return generate_department_response(state)
