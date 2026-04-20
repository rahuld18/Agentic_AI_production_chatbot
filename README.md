# 🤖 Autonomous Customer Support Agent (SaaS-Ready)

This repository contains a full-stack, production-ready AI agent built with **Gemini**, **FastAPI**, and **LangChain**. It's designed as an educational project to demonstrate how to build scalable, safe, and cost-effective AI systems.

## 🌟 Key Features

- **Brain**: Powered by `gemini-2.0-flash` for high-speed, cost-efficient reasoning.
- **RAG (Retrieval-Augmented Generation)**: Uses a local **FAISS** vector store and local embeddings (`all-MiniLM-L6-v2`) to provide document-grounded answers at **zero cost**.
- **Guardrails**: Built-in protection against **prompt injection** and length violations.
- **Escalation Logic**: Explicit "Escalate to Human" tool for complex queries or frustrated users.
- **Observability**: Custom middleware for logging requests, latency, and estimated token costs.
- **Persistence**: Local JSON-based chat history to maintain conversation context.

---

## 🏗️ Architecture Explained

### 1. The Knowledge Base (`ingest_docs.py`)
Standard RAG pipeline:
1. **Load**: Reads Markdown files from `data/docs/`.
2. **Chunk**: Splits text into 1000-character pieces with overlap to keep context intact.
3. **Embed**: Converts text to 384-dimensional vectors using a local CPU-based model (Small but powerful!).
4. **Store**: Indexing those vectors in FAISS for millisecond-speed retrieval.

### 2. The Agent Logic (`agent/`)
- **Brain (`brain.py`)**: Configures Gemini. Note the `temperature=0` setting—this ensures the agent is factual and doesn't "hallucinate" creative support answers.
- **Tools (`tools.py`)**: The agent doesn't just talk; it acts. It can search docs or trigger an escalation.
- **Guardrails (`guardrails.py`)**: Before the LLM even sees the message, we check for malicious patterns (Prompt Injection Defense).
- **Orchestrator (`orchestrator.py`)**: Uses LangChain's `AgentExecutor` to manage the "Think-Act-Observe" loop.

### 3. The API (`api/`)
- **FastAPI**: Provides a high-performance REST interface.
- **Middleware**: Every request is logged. Latency and costs are tracked, mimicking a real SaaS dashboard.
- **Persistence**: History is saved per `user_id`, allowing the agent to remember that you asked about "Auto-Scale" two messages ago.

---

## 🚀 Getting Started

### 1. Setup Environment
```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### 2. Ingest Documentation
```bash
python ingest_docs.py
```

### 3. Start the Server
```bash
uvicorn api.main:app --reload
```

### 4. Test it!
```bash
python demo.py
```

---

## 🛡️ Learning Points

- **Cost Optimization**: By using local embeddings and the `flash` model, we keep costs near zero.
- **Guardrails**: We demonstrate "Defense in Depth"—filtering input before it hits the LLM.
- **Observability**: Real production systems live and die by their logs. See `data/app.log` for details.
- **Escalation**: AI isn't perfect. Knowing *when* to stop and ask a human is a hallmark of a production-grade agent.

---

### 📝 Note on Customization
To change the company docs, simply add/edit `.md` files in `data/docs/` and re-run `python ingest_docs.py`.
