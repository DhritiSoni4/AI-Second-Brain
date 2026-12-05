import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.models import Memory

# Deterministic extractor: captures explicit decisions and stated preferences, no LLM required.
PATTERNS = [
    ("decision", r"(?:decision:|we decided to|we chose|decided to)\s+[^.!?\n]+"),
    ("preference", r"(?:we |i )?prefer\s+[^.!?\n]+"),
]


def extract_memories(db: Session, workspace_id: int, document_id: int, text: str) -> int:
    found = 0
    seen: set[str] = set()
    for kind, pattern in PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            content = match.group(0).strip()
            if content.lower() in seen:
                continue
            seen.add(content.lower())
            exists = db.scalar(
                select(Memory.id).where(Memory.workspace_id == workspace_id, Memory.content == content)
            )
            if not exists:
                db.add(
                    Memory(
                        workspace_id=workspace_id, kind=kind, content=content, source_document_id=document_id
                    )
                )
                found += 1
    return found
