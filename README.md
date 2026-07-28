# 🪐 Orbit — AI Second Brain for Developers

> **A production-grade AI knowledge workspace that remembers your projects, retrieves the right context, and answers with transparent citations.**

Orbit is a full-stack AI application built for developers who want a persistent memory for their work. Instead of relying solely on an LLM's limited context window, Orbit stores project knowledge, architecture decisions, technical documentation, notes, and conversations in a structured knowledge base. It retrieves only the most relevant information using **Retrieval-Augmented Generation (RAG)** and produces grounded, citation-backed responses.

Designed as an AI engineering project, Orbit demonstrates modern production patterns including document ingestion pipelines, long-term memory, semantic retrieval, modular service architecture, and scalable backend design.

<p align="center">
  <img src="https://img.shields.io/badge/Next.js-15-black?logo=next.js" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react" />
  <img src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python" />
  <img src="https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?logo=sqlalchemy" />
  <img src="https://img.shields.io/badge/OpenAI-API-412991?logo=openai" />
</p>

---

# ✨ Features

- 🧠 **Workspace-based knowledge management**
- 📄 **Document ingestion with intelligent chunking**
- 🔍 **Retrieval-Augmented Generation (RAG) pipeline**
- 💬 **Streaming AI chat**
- 🧩 **Automatic long-term memory extraction**
- 📚 **Citation-backed AI responses**
- 🔎 **Semantic search across project knowledge**
- 🏗️ **Modular FastAPI backend**
- ⚡ **Modern Next.js frontend**
- 🔐 **Ready for authentication & multi-user support**
- 🚀 **Designed for PostgreSQL + pgvector scalability**

---

# 📸 Preview

> *(Add screenshots/GIFs here once available.)*

| Dashboard | Chat | Search |
|-----------|------|--------|
| *(Screenshot)* | *(Screenshot)* | *(Screenshot)* |

---

# 🚀 Why Orbit?

Developers constantly lose valuable context across:

- Architecture documents
- Technical notes
- READMEs
- Design decisions
- Conversations
- Meeting notes
- Documentation

Orbit transforms scattered information into a searchable AI knowledge base.

Instead of asking:

> *"Where did we decide to use PostgreSQL?"*

or

> *"How was authentication implemented?"*

Orbit retrieves only the relevant context, builds an optimized prompt, and generates an answer with citations pointing back to the original source.

Unlike traditional chatbots, Orbit separates:

- **Knowledge Storage**
- **Knowledge Retrieval**
- **LLM Reasoning**

This makes responses significantly more reliable, scalable, and transparent.

---

# 🏗️ Architecture

```text
                        ┌──────────────────────────────┐
                        │        Next.js Frontend      │
                        │ Chat • Search • Dashboard    │
                        └──────────────┬───────────────┘
                                       │
                                   REST API
                                       │
                        ┌──────────────▼───────────────┐
                        │         FastAPI API          │
                        └──────────────┬───────────────┘
                                       │
      ┌───────────────┬────────────────┼───────────────┬────────────────┐
      │               │                │               │
      ▼               ▼                ▼               ▼
 Document        Memory Engine    Retrieval      Answer Generator
 Ingestion                         Pipeline
      │               │                │               │
      └───────────────┴────────────────┴───────────────┘
                         │
                  SQLAlchemy Persistence
                         │
         SQLite (Development) / PostgreSQL + pgvector
```

---

# 🧠 RAG Pipeline

```text
Knowledge

↓

Document Cleaning

↓

Chunking

↓

Metadata Generation

↓

Persistent Storage

↓

User Question

↓

Retrieval

↓

Ranking

↓

Context Builder

↓

LLM

↓

Grounded Response + Citations
```

---

# ✨ Core Features

## 🧠 Workspace Isolation

Each workspace stores its own:

- Documents
- Chats
- Memories
- Search Index
- AI Context

Projects remain completely isolated.

---

## 📄 Intelligent Document Ingestion

Supports ingestion of developer knowledge.

Current support:

- Notes
- Markdown
- Plain text

Planned:

- PDF
- DOCX
- CSV
- GitHub repositories

Pipeline:

```text
Upload

↓

Extract Text

↓

Clean

↓

Chunk

↓

Generate Metadata

↓

Store

↓

Ready for Retrieval
```

---

## 🔍 Retrieval-Augmented Generation

Orbit implements a production-style RAG pipeline.

Current implementation:

- Lexical retrieval
- Citation generation
- Context construction

Future upgrade path:

- OpenAI Embeddings
- PostgreSQL + pgvector
- Hybrid Search
- Re-ranking
- Vector Similarity

The retrieval layer is intentionally abstracted so it can be upgraded without changing the API.

---

## 💬 AI Chat

Features include:

- Streaming responses
- Markdown rendering
- Syntax highlighting
- Conversation history
- Citations
- Regenerate responses
- Loading states
- Error handling

---

## 🧩 Long-Term Memory

Orbit automatically extracts useful information from documents.

Examples:

- Framework preferences
- Architecture choices
- Project decisions
- Development conventions

Instead of remembering entire conversations, Orbit stores meaningful facts that improve future responses.

---

## 📚 Citation-Based Answers

Every AI response is grounded in retrieved knowledge.

Responses display:

- Source document
- Matching excerpt
- Supporting context

making every answer verifiable.

---

## 🔎 Global Search

Search naturally across:

- Documents
- Notes
- Memories
- Conversations

without requiring exact keyword matches.

---

## ⚙️ Modular Backend

```
backend/
│
├── api/
├── services/
│   ├── ingestion/
│   ├── retrieval/
│   ├── memory/
│   ├── answers/
│   └── chunking/
├── models/
├── schemas/
├── db/
└── tests/
```

Every module is independently testable and replaceable.

---

# 🛠️ Tech Stack

## Frontend

- Next.js 15
- React 19
- TypeScript
- Tailwind CSS
- shadcn/ui
- Framer Motion

## Backend

- FastAPI
- Python 3.12
- SQLAlchemy
- Alembic
- Pydantic

## AI

- OpenAI Responses API
- OpenAI Models
- Retrieval-Augmented Generation (RAG)

## Database

### Development

- SQLite

### Production

- PostgreSQL
- pgvector *(planned)*

---

# 📁 Project Structure

```text
orbit/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   └── types/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── db/
│   └── tests/
│
├── docker-compose.yml
└── README.md
```

---

# 🚀 Getting Started

## Prerequisites

- Node.js 20+
- Python 3.12+

---

## Backend

```bash
cd backend

python3 -m venv .venv

source .venv/bin/activate
# Windows
# .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

---

## Frontend

```bash
npm install

npm run dev
```

Visit:

```
http://localhost:3000
```

---

# 🔑 OpenAI Integration

Enable AI-generated responses by adding:

```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

Without an API key, Orbit still demonstrates:

- Document ingestion
- Chunking
- Memory extraction
- Retrieval
- Citation generation

using the local retrieval engine.

---

# 🧪 Testing

Frontend

```bash
npm run build
```

Backend

```bash
pytest -q
```

---

# 🐳 Docker

```bash
docker compose up --build
```

---

# 📈 Roadmap

### Knowledge

- [ ] PDF ingestion
- [ ] DOCX ingestion
- [ ] CSV ingestion
- [ ] GitHub repository sync
- [ ] Web page ingestion

### AI

- [ ] OpenAI Embeddings
- [ ] PostgreSQL + pgvector
- [ ] Hybrid retrieval
- [ ] Re-ranking
- [ ] Streaming responses
- [ ] Multi-model support

### Platform

- [ ] Clerk Authentication
- [ ] Background workers
- [ ] Supabase Storage
- [ ] Team workspaces
- [ ] MCP integration
- [ ] Local LLM support

---

# 🎯 Resume Highlights

This project demonstrates practical experience with:

- Retrieval-Augmented Generation (RAG)
- Context Engineering
- Long-Term Memory Systems
- Document Chunking
- AI Search Pipelines
- Semantic Retrieval
- SQLAlchemy
- FastAPI
- Next.js
- TypeScript
- Service-Oriented Architecture
- Modular Backend Design
- Citation-Based AI Systems

---

# 🤝 Contributing

Contributions are welcome!

Feel free to:

- Open issues
- Submit pull requests
- Suggest features
- Improve documentation

---

# 📄 License

Licensed under the **MIT License**.

---

<p align="center">
Built with ❤️ to explore the future of AI-powered developer productivity.
</p>