import re


def chunk_text(text: str, size: int = 700, overlap: int = 120) -> list[str]:
    """Split text on word boundaries with a small overlap for retrieval continuity."""
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    chunks, start = [], 0
    while start < len(normalized):
        end = min(len(normalized), start + size)
        if end < len(normalized):
            boundary = normalized.rfind(" ", start, end)
            end = boundary if boundary > start else end
        chunks.append(normalized[start:end].strip())
        if end == len(normalized):
            break
        start = max(end - overlap, start + 1)
    return chunks
