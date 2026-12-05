"""Context building: turn ranked hits into a bounded, de-duplicated, numbered context block."""

from dataclasses import dataclass

from app.services.retrieval import Hit


@dataclass(frozen=True)
class ContextItem:
    number: int
    hit: Hit


def build_context(hits: list[Hit], max_chars: int = 3200, max_per_document: int = 2) -> list[ContextItem]:
    """Keep the best hits within a character budget, at most ``max_per_document`` from one source."""
    per_doc: dict[int, int] = {}
    seen: set[str] = set()
    items: list[ContextItem] = []
    used = 0
    for hit in hits:
        key = " ".join(hit.chunk.text.split())[:120].lower()
        if key in seen or per_doc.get(hit.chunk.document_id, 0) >= max_per_document:
            continue
        if items and used + len(hit.chunk.text) > max_chars:
            continue
        seen.add(key)
        per_doc[hit.chunk.document_id] = per_doc.get(hit.chunk.document_id, 0) + 1
        used += len(hit.chunk.text)
        items.append(ContextItem(len(items) + 1, hit))
    return items


def render_context(items: list[ContextItem]) -> str:
    return "\n\n".join(f"[{i.number}] {i.hit.title}: {i.hit.chunk.text}" for i in items)
