"""Node: intent_classifier — classifies customer query into a department."""

import logging
import re
from typing import Any, Dict, Tuple

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage

from state import SupportState
from config import OLLAMA_BASE_URL, CHAT_MODEL, CLASSIFICATION_CONFIDENCE_THRESHOLD
from utils.constants import INTENT_KEYWORDS, INTENT_CATEGORIES, INTENT_PATTERNS
from utils.prompts import CLASSIFICATION_PROMPT

logger = logging.getLogger(__name__)

_llm: ChatOllama = None


def _get_llm() -> ChatOllama:
    """Return a singleton ChatOllama instance."""
    global _llm
    if _llm is None:
        _llm = ChatOllama(model=CHAT_MODEL, base_url=OLLAMA_BASE_URL)
    return _llm


def _rule_based_score(query: str) -> Tuple[str, float]:
    """Score each department based on keyword matches in the query.

    Returns a (department, confidence) tuple.
    """
    query_lower = query.lower()
    scores = {}
    for department, keywords in INTENT_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in query_lower)
        if count > 0:
            scores[department] = count
    if not scores:
        return ("", 0.0)
    best_dept = max(scores, key=scores.get)
    total = sum(scores.values())
    confidence = scores[best_dept] / total if total > 0 else 0.0
    return (best_dept, confidence)


def _llm_classify(query: str) -> str:
    """Use the LLM to classify the query into a department."""
    llm = _get_llm()
    prompt = CLASSIFICATION_PROMPT.format(query=query)
    response = llm.invoke([HumanMessage(content=prompt)])
    result = response.content.strip()
    valid_departments = {"Sales", "Technical", "Billing", "Account"}
    for dept in valid_departments:
        if dept in result:
            return dept
    logger.warning("LLM returned unrecognized department: %s", result)
    return ""


def intent_classifier(state: SupportState) -> Dict[str, Any]:
    """Classify the customer query into a department using a hybrid approach.

    Step 1: Rule-based keyword scoring.
    Step 2: If confidence < threshold or tie, fall back to LLM.

    Returns a partial state update with intent, department, and classification_confidence.
    """
    query = state.get("query", "")
    query_lower = query.lower()
    logger.info("Classifying query: %s", query)

    raw_intent = ""
    for keywords, intent_name in INTENT_PATTERNS:
        if any(kw in query_lower for kw in keywords):
            raw_intent = intent_name
            logger.info("Explicit intent match: %s -> %s", keywords, intent_name)
            break

    rule_dept, confidence = _rule_based_score(query)

    if confidence < CLASSIFICATION_CONFIDENCE_THRESHOLD or not rule_dept:
        logger.info(
            "Rule-based confidence %.2f below threshold %s. Falling back to LLM.",
            confidence,
            CLASSIFICATION_CONFIDENCE_THRESHOLD,
        )
        llm_dept = _llm_classify(query)
        if llm_dept:
            department = llm_dept
            confidence = 0.95
        else:
            department = rule_dept or "General"
            confidence = max(confidence, 0.5)
    else:
        department = rule_dept
        logger.info("Rule-based classification: %s (confidence=%.2f)", department, confidence)

    intent = raw_intent or f"{department.lower()}_query"
    logger.info("Classified department=%s, intent=%s, confidence=%.2f", department, intent, confidence)

    return {
        "intent": intent,
        "department": department,
        "classification_confidence": confidence,
        "workflow_path": state.get("workflow_path", []) + ["classifier"],
        "messages": [AIMessage(content=f"[Classification] Intent: {intent}, Department: {department}")],
    }
