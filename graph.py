"""LangGraph workflow graph for the AI-powered customer support system."""

import logging
import sqlite3
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import SupportState
from config import MEMORY_DB_PATH
from utils.constants import MEMORY_WORDS, MEMORY_OBJECTS
from utils.database import initialize_database

from nodes.load_memory import load_memory
from nodes.memory_recall import memory_recall
from nodes.classifier import intent_classifier
from nodes.rag import rag_node
from nodes.department_agent import sales_agent, technical_agent, billing_agent, account_agent
from nodes.approval import approval_router, human_approval
from nodes.supervisor import supervisor
from nodes.save_memory import save_memory

logger = logging.getLogger(__name__)


def memory_router(state: SupportState) -> Literal["memory", "normal"]:
    """Route to memory recall if query contains a memory word AND a memory object.

    Uses keyword-based detection:
      MEMORY_WORDS × MEMORY_OBJECTS

    Examples that match:
      "What was my previous issue?"
      "Show my history."
      "What did I ask before?"

    Returns the edge label to follow.
    """
    query = state.get("query", "").lower()

    has_word = any(w in query for w in MEMORY_WORDS)
    has_obj = any(o in query for o in MEMORY_OBJECTS)

    if has_word and has_obj:
        matched_words = [w for w in MEMORY_WORDS if w in query]
        matched_objs = [o for o in MEMORY_OBJECTS if o in query]
        logger.info(
            "Memory keywords detected (words=%s, objects=%s) -> routing to memory_recall.",
            matched_words,
            matched_objs,
        )
        return "memory"

    logger.info("No memory trigger detected -> routing to intent_classifier.")
    return "normal"


def route_to_agent(state: SupportState) -> str:
    """Route from rag to the appropriate department agent node."""
    department = state.get("department", "Sales")
    agent_map = {
        "Sales": "sales_agent",
        "Technical": "technical_agent",
        "Billing": "billing_agent",
        "Account": "account_agent",
    }
    agent = agent_map.get(department, "sales_agent")
    logger.info("Routing from rag to: %s", agent)
    return agent


def build_graph() -> StateGraph:
    """Construct and return the compiled LangGraph workflow."""
    initialize_database()

    builder = StateGraph(SupportState)

    builder.add_node("load_memory", load_memory)
    builder.add_node("memory_recall", memory_recall)
    builder.add_node("intent_classifier", intent_classifier)
    builder.add_node("rag", rag_node)
    builder.add_node("sales_agent", sales_agent)
    builder.add_node("technical_agent", technical_agent)
    builder.add_node("billing_agent", billing_agent)
    builder.add_node("account_agent", account_agent)
    builder.add_node("human_approval", human_approval)
    builder.add_node("supervisor", supervisor)
    builder.add_node("save_memory", save_memory)

    builder.add_edge(START, "load_memory")

    builder.add_conditional_edges(
        "load_memory",
        memory_router,
        {"memory": "memory_recall", "normal": "intent_classifier"},
    )

    builder.add_edge("memory_recall", "supervisor")

    builder.add_edge("intent_classifier", "rag")
    builder.add_conditional_edges(
        "rag",
        route_to_agent,
        {
            "sales_agent": "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent": "billing_agent",
            "account_agent": "account_agent",
        },
    )

    builder.add_conditional_edges(
        "sales_agent",
        approval_router,
        {"approval": "human_approval", "skip": "supervisor"},
    )
    builder.add_conditional_edges(
        "technical_agent",
        approval_router,
        {"approval": "human_approval", "skip": "supervisor"},
    )
    builder.add_conditional_edges(
        "billing_agent",
        approval_router,
        {"approval": "human_approval", "skip": "supervisor"},
    )
    builder.add_conditional_edges(
        "account_agent",
        approval_router,
        {"approval": "human_approval", "skip": "supervisor"},
    )

    builder.add_edge("human_approval", "supervisor")
    builder.add_edge("supervisor", "save_memory")
    builder.add_edge("save_memory", END)

    conn = sqlite3.connect(MEMORY_DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn)

    graph = builder.compile(checkpointer=checkpointer)
    logger.info("LangGraph workflow compiled successfully.")
    return graph
