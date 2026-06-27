"""SQLite database utilities for customer memory."""

import logging
import sqlite3
from typing import Any, Dict, List, Optional

from config import MEMORY_DB_PATH, MEMORY_SCHEMA_PATH

logger = logging.getLogger(__name__)


def get_connection() -> sqlite3.Connection:
    """Return a connection to the SQLite memory database."""
    conn = sqlite3.connect(MEMORY_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create the customer_memory table if it does not exist."""
    conn = get_connection()
    try:
        with open(MEMORY_SCHEMA_PATH, "r") as f:
            schema = f.read()
        conn.executescript(schema)
        conn.commit()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error("Failed to initialize database: %s", e)
        raise
    finally:
        conn.close()


def save_customer_memory(
    customer_id: str,
    customer_name: str,
    query: str,
    department: str,
    response: str,
) -> None:
    """Insert a new customer interaction record."""
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO customer_memory (customer_id, customer_name, query, department, response)
            VALUES (?, ?, ?, ?, ?)
            """,
            (customer_id, customer_name, query, department, response),
        )
        conn.commit()
        logger.info("Memory saved for customer %s (%s).", customer_id, customer_name)
    except Exception as e:
        logger.error("Failed to save memory: %s", e)
        raise
    finally:
        conn.close()


def load_customer_history(customer_id: str) -> List[Dict[str, Any]]:
    """Retrieve all past interactions for a given customer, newest first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT customer_name, query, department, response, created_at
            FROM customer_memory
            WHERE customer_id = ?
            ORDER BY created_at DESC
            LIMIT 5
            """,
            (customer_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    except Exception as e:
        logger.error("Failed to load history for %s: %s", customer_id, e)
        return []
    finally:
        conn.close()


def get_latest_issue(customer_id: str) -> Optional[str]:
    """Return the most recent non-memory-recall query for a customer, or None.

    Excludes queries matching any memory trigger phrase to avoid returning
    the memory-recall query itself.
    """
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT query
            FROM customer_memory
            WHERE customer_id = ?
              AND query NOT LIKE '%previous%'
              AND query NOT LIKE '%history%'
              AND query NOT LIKE '%last issue%'
              AND query NOT LIKE '%earlier issue%'
              AND query NOT LIKE '%what did i ask%'
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (customer_id,),
        ).fetchone()
        return row["query"] if row else None
    except Exception as e:
        logger.error("Failed to get latest issue for %s: %s", customer_id, e)
        return None
    finally:
        conn.close()
