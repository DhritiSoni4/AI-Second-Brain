# Orbit — AI Second Brain for Developers

Orbit is a full-stack, workspace-scoped knowledge assistant for developers. It ingests notes, breaks them into retrievable chunks, persists them, and answers questions with the exact source context used to answer.

![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)

## Why it is useful

Developer context is fragmented across architecture notes, READMEs, decisions, and conversations. Orbit makes that knowledge persistent and queryable without dumping an entire history into an LLM prompt.

```mermaid
flowchart LR
  A["Paste / upload knowledge"] --> B["Normalize + chunk"]
  B --> C[("Persistent store")]
  Q["Question"] --> R["Scoped retrieval"]
  C --> R
  R --> X["Context builder"] --> L["Grounded answer + citations"]
```

## Features

- **Workspace isolation** — knowledge, chats, chunks, and memories are always scoped to one workspace.
- **Document ingestion** — note ingestion is chunked with overlap and persisted through SQLAlchemy.
- **Retrieval pipeline** — dependency-free cosine-ranked lexical retrieval provides a working local baseline; answers include cited document excerpts.
- **Optional LLM synthesis** — set `OPENAI_API_KEY` to use OpenAI after retrieval; without it, the app remains fully demonstrable and returns retrieved context.
- **Memory extraction** — deterministic decision/preference extraction creates persistent memory signals from ingested text.
- **Modern UI** — a polished Next.js interface supports workspace creation, ingestion, cited chat, and global knowledge search.
- **API documentation** — FastAPI exposes interactive docs at [`/docs`](http://localhost:8000/docs).

## Architecture

```
frontend/ (Next.js 15 + TypeScript)
  └── src/components/dashboard.tsx  → calls FastAPI over HTTP

backend/ (FastAPI + SQLAlchemy)
  ├── app/api/        → typed REST routes
  ├── app/services/   → chunking, retrieval, answer generation, memory extraction
  ├── app/models/     → workspace, document, chunk, memory, chat persistence
  └── tests/          → ingestion-to-retrieval test
```

The local default is SQLite for zero-friction setup. The SQLAlchemy database URL is environment-configurable; use PostgreSQL + pgvector in deployment and swap the retrieval adapter for embedding/vector similarity when ready. This separation is intentional: the API and context-building contract do not change when the retrieval engine changes.

## Run locally

### Prerequisites

- Node.js 20+ (22 recommended)
- Python 3.12+

### 1. Start the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### 2. Start the frontend in another terminal

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Then:

1. Select **Add knowledge** and paste a note such as: `Decision: use FastAPI with Clerk authentication.`
2. Click **Index knowledge**.
3. Ask: “What handles authentication?”
4. Inspect the cited source excerpt below the answer.

To turn on LLM-written responses, add your key to `backend/.env`:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

## VS Code workflow

1. Open this folder in VS Code: `code .`
2. Install the workspace’s recommended extensions when prompted.
3. Create and activate the Python environment from the backend steps above, then choose it through **Python: Select Interpreter**.
4. Run **Terminal → Run Task** and start `Orbit: backend` and `Orbit: frontend` in separate terminals, or use the two commands above.
5. Use the built-in debugger/terminal to iterate. FastAPI reloads on backend changes; Next.js hot reloads the UI.

## Validation

```bash
# frontend
npm run build

# backend (from backend/ with .venv activated)
pytest -q
```

## Docker

```bash
docker compose up --build
```

## Resume-ready talking points

- Designed a modular RAG application with scoped ingestion, chunking, retrieval, context construction, and answer citations.
- Built a typed FastAPI service with SQLAlchemy persistence and tested the complete ingest → retrieve → answer flow.
- Created a production-style Next.js/TypeScript developer experience with loading states, search, knowledge ingestion, and transparent retrieval citations.
- Designed the retrieval service as a replaceable adapter, enabling a path from local lexical search to PostgreSQL/pgvector + embeddings without changing API consumers.

## Roadmap

- File extractors for PDF/DOCX/CSV and Supabase object storage
- OpenAI embeddings and PostgreSQL/pgvector similarity adapter
- Clerk auth with user ownership enforcement
- GitHub repository sync, streaming responses, and background workers

## License

MIT
# AI-Second-Brain
