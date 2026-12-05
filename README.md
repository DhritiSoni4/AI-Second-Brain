# Orbit: AI second brain for developers

[![CI](https://github.com/DhritiSoni4/AI-Second-Brain/actions/workflows/ci.yml/badge.svg)](https://github.com/DhritiSoni4/AI-Second-Brain/actions/workflows/ci.yml)

Notes, decision records and docs go in. Questions come out as **answers that cite the sources they were built from**. Orbit is a small, readable RAG pipeline: ingestion, structure-aware chunking, BM25 retrieval, context building with a budget, and citation-checked answer generation.

## What it does

```text
upload / paste ─► chunk (by heading + paragraph) ─► store (SQLAlchemy)
question ─► BM25 rank ─► context builder (dedupe, per-source cap, char budget)
        ─► LLM (Claude or OpenAI, or extractive fallback) ─► citation check ─► answer + sources
```

- **Chunking** ([`chunker.py`](backend/app/services/chunker.py)): never crosses a markdown heading, packs paragraphs up to a size limit, splits oversized paragraphs with overlap. The heading is stored with the chunk and shown in citations.
- **Retrieval** ([`retrieval.py`](backend/app/services/retrieval.py)): Okapi BM25 written from scratch, with stopword removal. The heading is indexed together with the body.
- **Context building** ([`context.py`](backend/app/services/context.py)): drops duplicate chunks, caps how many come from one document, stops at a character budget and numbers the survivors `[1]`, `[2]`...
- **Answers** ([`answer.py`](backend/app/services/answer.py)): Claude (if `ANTHROPIC_API_KEY`) or OpenAI (if `OPENAI_API_KEY`) must cite sources by number. Any `[n]` that points at a source that was not retrieved is stripped and reported. With no key, an **extractive mode** returns the top passages with their citations, and the UI labels the answer as such.
- **Memories** ([`memory.py`](backend/app/services/memory.py)): a deterministic extractor stores explicit decisions ("Decision: ...", "we decided to ...") and stated preferences.
- **UI**: Next.js dashboard with workspaces, cited chat (clickable `[n]` chips linked to the retrieved passages), ⌘K search, sample loader, file upload (`.md`, `.txt`, `.rst`), document delete and a memories panel.

## Honest limits

- Retrieval is **lexical** (BM25). It will miss paraphrases with no shared words. There are no embeddings or vector store; a dense or hybrid retriever is the obvious next step.
- No streaming responses, authentication or background workers yet. Workspaces are not access-controlled.
- Only plain-text formats are ingested (no PDF/DOCX).
- The citation check validates that cited numbers exist, not that the sentence is faithful to the source.

## Run it

```bash
# backend (SQLite by default)
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # optional: add ANTHROPIC_API_KEY or OPENAI_API_KEY
uvicorn app.main:app --reload   # http://localhost:8000/docs

# frontend
npm install && npm run dev      # http://localhost:3000
```

Open the dashboard, click **Load samples**, then ask "Why did we choose Clerk?". Or `docker compose up --build`.

Checks (same as CI):

```bash
cd backend && ruff check . && ruff format --check . && pytest -q
npm run typecheck && npm test && npm run build
```

## Deploy a read-only demo

No secrets needed. With `DEMO_MODE=true` the server preloads the sample notes, blocks every write (add, upload, delete) and answers in extractive mode.

1. **API on Render:** New > Blueprint > this repo (uses [`render.yaml`](render.yaml)). Set `CORS_ORIGINS` to your web URL.
2. **Web on Vercel:** import the repo, framework Next.js, set `NEXT_PUBLIC_API_BASE=https://<your-render-url>/api`.
3. Free-tier storage is ephemeral and the API sleeps when idle; the samples reload on every start.

## Stack

FastAPI, SQLAlchemy, Pydantic · Anthropic / OpenAI SDKs · Next.js 15, React 19, TypeScript, Tailwind · pytest, Vitest, Ruff, GitHub Actions.

## Roadmap

- Embeddings with pgvector and hybrid (BM25 + dense) retrieval, evaluated against BM25 alone
- Streaming answers, PDF/DOCX/GitHub ingestion, authentication
