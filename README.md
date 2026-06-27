
# Author

Harsh Singh - 23BCE1090

B.Tech Computer Science and Engineering

VIT Chennai

---

# AI-Powered Customer Support Automation System

A multi-agent customer support automation platform built using **LangGraph**, **LangChain**, **Ollama**, **FAISS**, and **SQLite Memory**.

The system automates customer support workflows by classifying customer queries, retrieving relevant information from company documents, routing requests to specialized support agents, maintaining conversation memory, and escalating high-risk requests to a human supervisor.

---

# Features

* Multi-Agent Architecture using LangGraph
* Intent Classification and Conditional Routing
* Retrieval-Augmented Generation (RAG)
* SQLite-based Customer Memory
* Human-in-the-Loop Approval Workflow
* Supervisor Agent Validation
* Interactive Chat Session
* Workflow Logging and Execution Summary

---

# System Architecture

```text
Customer Query
↓
Load Memory
↓
Memory Recall? ── Yes → Memory Agent → Supervisor → Save Memory
↓ No
Intent Classification
↓
RAG Retrieval
↓
Department Routing
├── Sales Agent
├── Technical Agent
├── Billing Agent
└── Account Agent
↓
Human Approval (if required)
↓
Supervisor Agent
↓
Save Memory
↓
Final Response
```
---

# Technologies Used

* Python 3.12
* LangGraph
* LangChain
* Ollama
* FAISS
* SQLite
* Nomic Embeddings
* Local LLMs

---

# Project Structure

```text
customer_support_system/
│
├── docs/
├── memory/
├── nodes/
├── rag/
├── screenshots/
├── utils/
│
├── app.py
├── graph.py
├── state.py
├── config.py
└── README.md
```

---

# Installation

## Clone Repository

```bash
git clone <repository-url>
cd customer_support_system
```

## Create Virtual Environment

```bash
python -m venv venv
```

Activate:

Windows:

```bash
venv\Scripts\activate
```

Linux:

```bash
source venv/bin/activate
```

---

# Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Install Ollama Models

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
```

---

# Build Vector Database

```bash
python -m rag.build_index
```

---

# Run Application

```bash
python app.py
```

---

# Knowledge Base Documents

The RAG pipeline uses:

* Company Policy Document
* Pricing Guide
* Technical Manual
* FAQ Document

---

# Human Approval Requests

The following requests require supervisor approval:

* Refund Requests
* Subscription Cancellation
* Compensation Requests
* Account Closure Requests
* Escalation Requests

---

# Demonstration Queries

1. What are the pricing plans available for your software?
2. I forgot my account password.
3. My application crashes whenever I upload a file.
4. I need a refund for my annual subscription.
5. What was my previous support issue?


