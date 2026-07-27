import math
import re
from collections import Counter
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.models import Chunk, Document


def _tokens(value: str) -> list[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z0-9_-]{1,}", value.lower())


def search_chunks(db: Session, workspace_id: int, query: str, limit: int = 5):
    """Dependency-free lexical semantic baseline; replace with pgvector in production."""
    rows = db.execute(select(Chunk, Document.title).join(Document, Chunk.document_id == Document.id).where(Chunk.workspace_id == workspace_id)).all()
    query_counts = Counter(_tokens(query))
    scored = []
    for chunk, title in rows:
        terms = Counter(_tokens(chunk.text))
        dot = sum(query_counts[t] * terms[t] for t in query_counts)
        if not dot:
            continue
        denominator = math.sqrt(sum(v*v for v in query_counts.values())) * math.sqrt(sum(v*v for v in terms.values()))
        score = dot / denominator if denominator else 0
        scored.append((score, chunk, title))
    return sorted(scored, key=lambda item: item[0], reverse=True)[:limit]
