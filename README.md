# 🪐 Orbit
### AI Second Brain for Developers

> **Remember every project. Search every decision. Chat with your knowledge.**

Orbit is an AI-powered knowledge workspace that gives developers a persistent memory across projects.

Instead of repeatedly searching through documentation, notes, architecture decisions, and conversations, Orbit retrieves the most relevant context using Retrieval-Augmented Generation (RAG) and generates grounded answers with transparent citations.

Built to explore production AI engineering, Orbit demonstrates modern techniques such as long-term memory, semantic retrieval, context engineering, document ingestion, and modular AI system design.

---

## Demo

> 🚧 Coming Soon

- Dashboard
- Knowledge Ingestion
- AI Chat
- Semantic Search
- Citations

---

# Why Orbit?

Large Language Models are powerful.

But they forget.

Every new conversation starts with an empty context window.

Orbit changes that.

It continuously builds a searchable knowledge base from your work so the AI can answer questions using your own information rather than generic internet knowledge.

Instead of asking

> "What authentication system did we choose?"

and manually finding the answer...

Orbit retrieves the exact discussion, builds an optimized context window, and responds with citations pointing to the original source.

---

# Features

## 🧠 Persistent Memory

Store project knowledge permanently.

- Architecture notes
- Technical decisions
- Documentation
- Conversations
- Developer preferences

---

## 📚 Retrieval-Augmented Generation

A complete RAG pipeline:

```text
Knowledge

↓

Chunking

↓

Indexing

↓

Retrieval

↓

Context Building

↓

LLM

↓

Grounded Response
```

Only the most relevant information is sent to the model.

---

## 🔍 Semantic Search

Search naturally.

```
How does authentication work?

Where did we discuss Docker?

Explain our API architecture.

Why did we migrate to PostgreSQL?
```

No exact keyword matching required.

---

## 💬 AI Workspace

Modern AI chat interface featuring

- Streaming responses
- Markdown
- Code highlighting
- Conversation history
- Transparent citations

---

## 📄 Knowledge Ingestion

Current

- Markdown
- Notes
- Plain text

Roadmap

- PDF
- DOCX
- GitHub repositories
- Web pages

---

## 📖 Citation-Based Answers

Every response includes the retrieved context used by the model.

Instead of simply trusting the AI, users can verify exactly where every answer originated.

---

## ⚙ Modular Architecture

Orbit separates every stage of the AI pipeline.

```text
Frontend

↓

API

↓

Document Processing

↓

Memory

↓

Retrieval

↓

Context Builder

↓

LLM

↓

Answer
```

Each component can evolve independently without affecting the rest of the system.

---

# Tech Stack

### Frontend

- Next.js 15
- React 19
- TypeScript
- Tailwind CSS

### Backend

- FastAPI
- Python
- SQLAlchemy
- Alembic

### AI

- OpenAI
- RAG
- Context Engineering

### Database

Development

- SQLite

Production

- PostgreSQL
- pgvector

---

# Repository Structure

```text
backend/
    api/
    services/
    models/
    schemas/
    db/
    tests/

frontend/
    app/
    components/
    hooks/
    lib/
    types/
```

---

# Local Development

Backend

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Frontend

```bash
npm install

npm run dev
```

---

# Engineering Highlights

Orbit demonstrates practical experience with

- Retrieval-Augmented Generation (RAG)
- Context Engineering
- Long-Term Memory Systems
- AI Search Pipelines
- Document Chunking
- FastAPI
- Next.js
- SQLAlchemy
- Service-Oriented Architecture
- Modular Backend Design

---

# Future Work

- OpenAI Embeddings
- PostgreSQL + pgvector
- Hybrid Retrieval
- GitHub Integration
- Background Workers
- Streaming
- Authentication
- Multi-workspace Collaboration
- MCP Support
- Local LLMs

---

# Why I Built This

Most AI applications simply wrap an LLM API.

Orbit focuses on everything around the model—the systems that make AI applications reliable, scalable, and useful.

The project explores how modern AI products manage knowledge, retrieve context efficiently, and generate trustworthy responses grounded in user data.

---

## License

MIT