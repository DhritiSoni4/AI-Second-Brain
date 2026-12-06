"""Hybrid retrieval: BM25 (lexical) and dense embeddings (semantic), fused with reciprocal rank fusion."""

import math
import re
from collections import Counter
from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import Chunk, ChunkEmbedding, Document
from app.services.embeddings import Embedder, from_bytes, get_embedder, to_bytes

STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "have",
        "how",
        "i",
        "in",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "our",
        "that",
        "the",
        "this",
        "to",
        "was",
        "we",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
        "do",
        "does",
        "did",
        "can",
    ]
)
K1, B = 1.5, 0.75
RRF_K = 60  # standard reciprocal-rank-fusion constant


def tokenize(text: str) -> list[str]:
    return [
        t for t in re.findall(r"[a-z0-9][a-z0-9_.+-]*", text.lower()) if t not in STOPWORDS and len(t) > 1
    ]


@dataclass(frozen=True)
class Hit:
    score: float
    chunk: Chunk
    title: str
    matched_by: str = "keyword"  # keyword | semantic | both


def bm25_rank(query: str, documents: list[list[str]]) -> list[float]:
    """Okapi BM25 scores for ``query`` against pre-tokenized documents."""
    if not documents:
        return []
    n = len(documents)
    avg_len = sum(len(d) for d in documents) / n or 1.0
    df: Counter[str] = Counter()
    for doc in documents:
        df.update(set(doc))
    terms = set(tokenize(query))
    scores = []
    for doc in documents:
        tf = Counter(doc)
        score = 0.0
        for term in terms:
            if tf[term] == 0:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            score += idf * tf[term] * (K1 + 1) / (tf[term] + K1 * (1 - B + B * len(doc) / avg_len))
        scores.append(score)
    return scores


def reciprocal_rank_fusion(rankings: list[list[int]]) -> dict[int, float]:
    """Fuse ranked lists of row indexes. Rank-based, so BM25 scores and cosines never need rescaling."""
    fused: dict[int, float] = {}
    for ranking in rankings:
        for rank, index in enumerate(ranking):
            fused[index] = fused.get(index, 0.0) + 1.0 / (RRF_K + rank + 1)
    return fused


def dense_rank(query_vec: np.ndarray, matrix: np.ndarray, min_score: float) -> list[int]:
    """Row indexes by cosine similarity (vectors are unit length), dropping anything below the floor."""
    if matrix.size == 0:
        return []
    sims = matrix @ query_vec
    order = np.argsort(-sims)
    return [int(i) for i in order if sims[i] >= min_score]


def _chunk_vectors(db: Session, chunks: list[Chunk], embedder: Embedder) -> np.ndarray:
    """Vectors for ``chunks``, embedding and storing any that are missing or from another model."""
    stored = {
        e.chunk_id: e
        for e in db.execute(select(ChunkEmbedding).where(ChunkEmbedding.chunk_id.in_([c.id for c in chunks])))
        .scalars()
        .all()
    }
    missing = [c for c in chunks if c.id not in stored or stored[c.id].model != embedder.name]
    if missing:
        vectors = embedder.embed([f"{c.heading}\n{c.text}" for c in missing])
        for chunk, vec in zip(missing, vectors, strict=True):
            row = stored.get(chunk.id) or ChunkEmbedding(chunk_id=chunk.id)
            row.model, row.vector = embedder.name, to_bytes(vec)
            db.merge(row)
            stored[chunk.id] = row
        db.commit()
    return np.stack([from_bytes(stored[c.id].vector) for c in chunks])


def search_chunks(
    db: Session, workspace_id: int, query: str, limit: int = 5, embedder: Embedder | None = None
) -> list[Hit]:
    rows = db.execute(
        select(Chunk, Document.title)
        .join(Document, Chunk.document_id == Document.id)
        .where(Chunk.workspace_id == workspace_id)
    ).all()
    if not rows:
        return []
    # The heading is indexed with the body so "authentication" finds the "## Authentication" section.
    scores = bm25_rank(query, [tokenize(f"{c.heading} {c.text}") for c, _ in rows])
    lexical = [i for i in sorted(range(len(rows)), key=lambda i: scores[i], reverse=True) if scores[i] > 0]

    embedder = embedder or get_embedder()
    semantic: list[int] = []
    if embedder is not None:
        matrix = _chunk_vectors(db, [c for c, _ in rows], embedder)
        semantic = dense_rank(embedder.embed([query])[0], matrix, get_settings().dense_min_score)

    if not semantic:  # no embedder, or nothing semantically close: plain BM25 with its own scores
        return [Hit(scores[i], rows[i][0], rows[i][1], "keyword") for i in lexical[:limit]]

    fused = reciprocal_rank_fusion([lexical, semantic])
    hits = []
    for i in sorted(fused, key=fused.__getitem__, reverse=True)[:limit]:
        by = "both" if i in lexical and i in semantic else "keyword" if i in lexical else "semantic"
        hits.append(Hit(fused[i], rows[i][0], rows[i][1], by))
    return hits
