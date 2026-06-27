"""State definition for the LangGraph customer support workflow."""

from typing import TypedDict, Annotated, List
from langgraph.graph.message import add_messages


class SupportState(TypedDict):
    customer_id: str
    customer_name: str

    query: str

    intent: str
    department: str
    classification_confidence: float

    retrieved_documents: List[str]
    retrieved_context: str
    retrieved_doc_count: int

    previous_issue: str
    conversation_history: str

    requires_approval: bool
    approval_status: str

    agent_response: str
    final_response: str

    workflow_path: List[str]

    messages: Annotated[list, add_messages]
