"""BM25 ranking over a workspace's chunks (lexical retrieval; no embeddings)."""

import math
import re
from collections import Counter
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.models import Chunk, Document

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


def tokenize(text: str) -> list[str]:
    return [
        t for t in re.findall(r"[a-z0-9][a-z0-9_.+-]*", text.lower()) if t not in STOPWORDS and len(t) > 1
    ]


@dataclass(frozen=True)
class Hit:
    score: float
    chunk: Chunk
    title: str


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


def search_chunks(db: Session, workspace_id: int, query: str, limit: int = 5) -> list[Hit]:
    rows = db.execute(
        select(Chunk, Document.title)
        .join(Document, Chunk.document_id == Document.id)
        .where(Chunk.workspace_id == workspace_id)
    ).all()
    # The heading is indexed with the body so "authentication" finds the "## Authentication" section.
    scores = bm25_rank(query, [tokenize(f"{c.heading} {c.text}") for c, _ in rows])
    hits = [Hit(s, c, t) for s, (c, t) in zip(scores, rows, strict=True) if s > 0]
    return sorted(hits, key=lambda h: h.score, reverse=True)[:limit]
