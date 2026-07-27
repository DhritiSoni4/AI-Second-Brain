import re
from sqlalchemy.orm import Session
from app.models.models import Memory


def extract_memories(db: Session, workspace_id: int, document_id: int, text: str) -> int:
    """Small deterministic extractor to make the local demo useful without an LLM."""
    patterns = [("decision", r"(?:decision|decided|we chose)[:\s]+([^.!?]+)"), ("preference", r"(?:prefer|uses|using)\s+([^.!?]+)")]
    found = 0
    for kind, pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            content = match.group(0).strip()
            exists = db.query(Memory).filter_by(workspace_id=workspace_id, content=content).first()
            if not exists:
                db.add(Memory(workspace_id=workspace_id, kind=kind, content=content, source_document_id=document_id))
                found += 1
    return found
