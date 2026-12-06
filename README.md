# Orbit: AI second brain for developers

[![CI](https://github.com/DhritiSoni4/AI-Second-Brain/actions/workflows/ci.yml/badge.svg)](https://github.com/DhritiSoni4/AI-Second-Brain/actions/workflows/ci.yml)

Notes, decision records and docs go in. Questions come out as **answers that cite the sources they were built from**. Orbit is a small, readable RAG pipeline: ingestion, structure-aware chunking, hybrid retrieval (BM25 + dense embeddings), context building with a budget, and citation-checked answer generation.

## What it does

```text
upload / paste ─► chunk (by heading + paragraph) ─► store (SQLAlchemy)
question ─► BM25 rank + embedding rank ─► rank fusion ─► context builder (dedupe, per-source cap, char budget)
        ─► LLM (Claude or OpenAI, or extractive fallback) ─► citation check ─► answer + sources
```

- **Chunking** ([`chunker.py`](backend/app/services/chunker.py)): never crosses a markdown heading, packs paragraphs up to a size limit, splits oversized paragraphs with overlap using LangChain's `RecursiveCharacterTextSplitter` (`langchain-text-splitters`). The heading is stored with the chunk and shown in citations.
- **Retrieval** ([`retrieval.py`](backend/app/services/retrieval.py)): hybrid. Okapi BM25 written from scratch (stopwords removed, heading indexed with the body) finds exact terms; dense embeddings ([`embeddings.py`](backend/app/services/embeddings.py): `BAAI/bge-small-en-v1.5` locally through fastembed, or OpenAI `text-embedding-3-small`) find paraphrases. Both backends sit behind LangChain's `Embeddings` interface (`langchain-core`; the OpenAI one is `langchain-openai`'s `OpenAIEmbeddings`, the local one is a small `Embeddings` subclass over fastembed), and a thin adapter normalises vectors and tags the model, so another LangChain embedding provider is a one-line addition. The two ranked lists are merged with reciprocal rank fusion, so BM25 scores and cosines never need rescaling. A cosine floor (`DENSE_MIN_SCORE`, 0.6) stops unrelated chunks from counting as semantic matches. Vectors are stored in SQL per chunk, tagged with the model, and computed lazily on first search. Each hit says whether it was matched by `keyword`, `semantic` or `both`.
- **Context building** ([`context.py`](backend/app/services/context.py)): drops duplicate chunks, caps how many come from one document, stops at a character budget and numbers the survivors `[1]`, `[2]`...
- **Answers** ([`answer.py`](backend/app/services/answer.py)): Claude (if `ANTHROPIC_API_KEY`) or OpenAI (if `OPENAI_API_KEY`) must cite sources by number. Any `[n]` that points at a source that was not retrieved is stripped and reported. With no key, an **extractive mode** returns the top passages with their citations, and the UI labels the answer as such.
- **Memories** ([`memory.py`](backend/app/services/memory.py)): a deterministic extractor stores explicit decisions ("Decision: ...", "we decided to ...") and stated preferences.
- **UI**: Next.js dashboard with workspaces, cited chat (clickable `[n]` chips linked to the retrieved passages), ⌘K search, sample loader, file upload (`.md`, `.txt`, `.rst`), document delete and a memories panel.

## Honest limits

- LangChain is used for the text splitter and the embeddings interface only. Retrieval, rank fusion, context building and citation checking are written directly (no chains or agents), so each step is easy to read and test.
- Dense search is **optional**: it needs `pip install -r backend/requirements-dense.txt` (or an OpenAI key). Without either, Orbit falls back to BM25 only and still works, but misses paraphrases. The hosted demo runs BM25 only, to fit a small free instance.
- Vectors are brute-forced with NumPy over a workspace's chunks, fine for thousands of chunks, not millions. There is no vector database (pgvector/FAISS) and no benchmark of hybrid vs BM25 on a labelled set yet; the 0.6 floor was set by hand on a few queries.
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

- Evaluate hybrid vs BM25 on a labelled question set (recall@k), and move vectors to pgvector for large workspaces
- Streaming answers, PDF/DOCX/GitHub ingestion, authentication
