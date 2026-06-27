"""Application configuration constants."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
# Set via CHAT_MODEL env var; defaults to a fast local model.
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemma3:4b-it-qat")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

DOCS_DIR = BASE_DIR / "docs"
RAG_VECTOR_STORE_DIR = BASE_DIR / "rag" / "vector_store"
MEMORY_DB_PATH = os.getenv("MEMORY_DB_PATH", str(BASE_DIR / "memory" / "memory.db"))
MEMORY_SCHEMA_PATH = BASE_DIR / "memory" / "schema.sql"

COMPANY_POLICY_PATH = DOCS_DIR / "company_policy.txt"
PRICING_GUIDE_PATH = DOCS_DIR / "pricing_guide.txt"
TECHNICAL_MANUAL_PATH = DOCS_DIR / "technical_manual.txt"
FAQ_PATH = DOCS_DIR / "faq.txt"

RETRIEVER_K = 2
CLASSIFICATION_CONFIDENCE_THRESHOLD = 0.7
