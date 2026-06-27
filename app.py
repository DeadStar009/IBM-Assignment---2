"""Main entry point for the AI-powered Customer Support Automation System.

Run this script to start the interactive demo.
"""

import logging
import sys
import time

from colorama import Fore, Style, init
init(autoreset=True)

from graph import build_graph
from state import SupportState
from utils.helpers import build_initial_state

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("faiss").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

SAMPLE_QUERIES = [
    {
        "id": "cust-001",
        "name": "Alice Johnson",
        "query": "What are the pricing plans available for your software?",
    },
    {
        "id": "cust-002",
        "name": "Bob Smith",
        "query": "I forgot my account password.",
    },
    {
        "id": "cust-003",
        "name": "Charlie Brown",
        "query": "My application crashes whenever I upload a file.",
    },
    {
        "id": "cust-004",
        "name": "Diana Prince",
        "query": "I need a refund for my annual subscription.",
    },
    {
        "id": "cust-005",
        "name": "Alice Johnson",
        "query": "What was my previous support issue?",
    },
]


def print_result(state: SupportState, execution_time: float) -> None:
    """Print a compact workflow summary suitable for screenshots."""
    workflow_path = state.get("workflow_path", [])
    path_display = "\n".join(
        [workflow_path[0]] + [f"→ {step}" for step in workflow_path[1:]]
    ) if workflow_path else ""

    approval = state.get("approval_status", "N/A")
    approval_colored = {
        "approved": Fore.GREEN + approval + Style.RESET_ALL,
        "rejected": Fore.RED + approval + Style.RESET_ALL,
        "not_required": Fore.BLUE + approval + Style.RESET_ALL,
        "pending": Fore.YELLOW + approval + Style.RESET_ALL,
    }.get(approval, approval)

    print()
    print(Fore.CYAN + "=" * 60)
    print(Fore.CYAN + "WORKFLOW SUMMARY")
    print(Fore.CYAN + "=" * 60)
    print(f"Customer ID  : {state.get('customer_id', 'N/A')}")
    print(f"Customer     : {state.get('customer_name', 'N/A')}")
    print(f"Department   : {state.get('department', 'N/A')}")
    print(f"Intent       : {state.get('intent', 'N/A')}")
    print(f"Approval     : {approval_colored}")
    print(f"RAG Docs     : {state.get('retrieved_doc_count', 0)}")
    print(f"Execution    : {execution_time:.2f} sec")
    print(Fore.CYAN + "=" * 60)
    print()
    print(Fore.YELLOW + "WORKFLOW PATH")
    print(Fore.YELLOW + "-" * 60)
    print(path_display)
    print(Fore.YELLOW + "-" * 60)
    print()
    print(Fore.GREEN + "FINAL RESPONSE")
    print(Fore.GREEN + "-" * 60)
    print(state.get("final_response", "No response generated."))
    print(Fore.GREEN + "=" * 60)
    print()


def run_query(
    graph,
    customer_id: str,
    customer_name: str,
    query: str,
) -> None:
    """Execute a single query and print the result."""
    state = build_initial_state(
        customer_id=customer_id,
        customer_name=customer_name,
        query=query,
    )

    logger.info("Processing query for %s (%s): %s", customer_name, customer_id, query)

    start_time = time.time()
    try:
        result = graph.invoke(
            state,
            config={"configurable": {"thread_id": customer_id}},
        )
        execution_time = time.time() - start_time
        print_result(result, execution_time)
    except Exception as e:
        logger.error("Error processing query: %s", e)
        print(f"\nAn error occurred: {e}\n")


def interactive_session(graph) -> None:
    """Run an interactive multi-turn chat session."""
    customer_id = input("Customer ID: ").strip() or "cust-session"
    customer_name = input("Customer Name: ").strip() or "Session User"
    print()
    print(f"Starting session for {customer_name} ({customer_id}).")
    print("Type 'exit' to end the session.")
    print()

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not query:
            continue
        if query.lower() == "exit":
            print("Ending session. Goodbye!")
            break

        print()
        run_query(graph, customer_id, customer_name, query)


def main() -> None:
    """Run the interactive demo."""
    graph = build_graph()

    print()
    print(Fore.CYAN + "=" * 60)
    print(Fore.CYAN + "AI-Powered Customer Support Automation System")
    print(Fore.CYAN + "LangGraph + RAG + SQLite Memory + Human-in-the-Loop")
    print(Fore.CYAN + "=" * 60)
    print()
    print("Select a demo query or enter your own:")
    for i, sample in enumerate(SAMPLE_QUERIES, 1):
        print(f"  {i}. [{sample['id']}] {sample['name']}: {sample['query']}")
    print(f"  {len(SAMPLE_QUERIES) + 1}. Enter a custom query")
    print(f"  {len(SAMPLE_QUERIES) + 2}. Start Interactive Chat Session")
    print(f"  {len(SAMPLE_QUERIES) + 3}. Exit")

    while True:
        print()
        choice = input("Your choice (1-{}): ".format(len(SAMPLE_QUERIES) + 3)).strip()

        if choice == str(len(SAMPLE_QUERIES) + 3):
            print("Exiting. Goodbye!")
            break

        if choice == str(len(SAMPLE_QUERIES) + 2):
            interactive_session(graph)
            continue

        if choice == str(len(SAMPLE_QUERIES) + 1):
            customer_id = input("Customer ID: ").strip() or "cust-custom"
            customer_name = input("Customer name: ").strip() or "Custom User"
            query = input("Your query: ").strip()
            if not query:
                print("Query cannot be empty.")
                continue
            sample = {"id": customer_id, "name": customer_name, "query": query}
        else:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(SAMPLE_QUERIES):
                    sample = SAMPLE_QUERIES[idx]
                    print(f"\n[{sample['id']}] {sample['name']}: {sample['query']}")
                    print("Processing...\n")
                else:
                    print("Invalid choice. Please try again.")
                    continue
            except ValueError:
                print("Invalid choice. Please try again.")
                continue

        run_query(graph, sample["id"], sample["name"], sample["query"])


if __name__ == "__main__":
    main()
