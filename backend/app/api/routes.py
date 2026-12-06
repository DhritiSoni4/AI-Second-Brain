from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.models import ChatMessage, Chunk, ChunkEmbedding, Document, Memory, Workspace
from app.schemas.api import (
    ChatRequest,
    ChatResponse,
    Citation,
    DocumentOut,
    IngestRequest,
    IngestResult,
    MemoryOut,
    MessageOut,
    SearchHit,
    WorkspaceCreate,
    WorkspaceOut,
)
from app.seed import SAMPLES
from app.services.answer import compose_answer
from app.services.chunker import chunk_document
from app.services.context import build_context
from app.services.memory import extract_memories
from app.services.retrieval import search_chunks


def writes_allowed() -> None:
    if get_settings().demo_mode:
        raise HTTPException(403, "This is a read-only demo. Run Orbit locally to add or delete notes.")


router = APIRouter(prefix="/api")
MAX_UPLOAD_BYTES = 1_000_000
TEXT_SUFFIXES = (".md", ".markdown", ".txt", ".rst")


def workspace_or_404(db: Session, workspace_id: int) -> Workspace:
    workspace = db.get(Workspace, workspace_id)
    if not workspace:
        raise HTTPException(404, "Workspace not found")
    return workspace


def ingest_samples(db: Session, workspace_id: int) -> list[IngestResult]:
    existing = set(db.scalars(select(Document.title).where(Document.workspace_id == workspace_id)).all())
    return [_ingest(db, workspace_id, t, c, "sample") for t, c in SAMPLES if t not in existing]


def _ingest(db: Session, workspace_id: int, title: str, content: str, source_type: str) -> IngestResult:
    document = Document(workspace_id=workspace_id, title=title, content=content, source_type=source_type)
    db.add(document)
    db.flush()
    chunks = chunk_document(content)
    db.add_all(
        Chunk(workspace_id=workspace_id, document_id=document.id, ordinal=i, text=c.text, heading=c.heading)
        for i, c in enumerate(chunks)
    )
    memories = extract_memories(db, workspace_id, document.id, content)
    db.commit()
    return IngestResult(document_id=document.id, chunks_created=len(chunks), memories_extracted=memories)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/config")
def public_config() -> dict[str, bool]:
    return {"demo": get_settings().demo_mode}


@router.get("/workspaces", response_model=list[WorkspaceOut])
def list_workspaces(db: Session = Depends(get_db)) -> list[Workspace]:
    return list(db.scalars(select(Workspace).order_by(Workspace.created_at)).all())


@router.post(
    "/workspaces", response_model=WorkspaceOut, status_code=201, dependencies=[Depends(writes_allowed)]
)
def create_workspace(payload: WorkspaceCreate, db: Session = Depends(get_db)) -> Workspace:
    if db.scalar(select(Workspace).where(Workspace.name == payload.name)):
        raise HTTPException(409, "A workspace with that name already exists")
    workspace = Workspace(name=payload.name)
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace


@router.post(
    "/workspaces/{workspace_id}/documents",
    response_model=IngestResult,
    status_code=201,
    dependencies=[Depends(writes_allowed)],
)
def ingest_document(workspace_id: int, payload: IngestRequest, db: Session = Depends(get_db)) -> IngestResult:
    workspace_or_404(db, workspace_id)
    return _ingest(db, workspace_id, payload.title, payload.content, payload.source_type)


@router.post(
    "/workspaces/{workspace_id}/upload",
    response_model=IngestResult,
    status_code=201,
    dependencies=[Depends(writes_allowed)],
)
async def upload_document(workspace_id: int, file: UploadFile, db: Session = Depends(get_db)) -> IngestResult:
    workspace_or_404(db, workspace_id)
    name = file.filename or "upload.txt"
    if not name.lower().endswith(TEXT_SUFFIXES):
        raise HTTPException(415, "Only .md, .txt and .rst files are supported")
    raw = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is larger than 1 MB")
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise HTTPException(415, "File is not valid UTF-8 text") from error
    if not content.strip():
        raise HTTPException(422, "File is empty")
    return _ingest(db, workspace_id, name, content, "upload")


@router.post(
    "/workspaces/{workspace_id}/seed",
    response_model=list[IngestResult],
    status_code=201,
    dependencies=[Depends(writes_allowed)],
)
def seed_samples(workspace_id: int, db: Session = Depends(get_db)) -> list[IngestResult]:
    workspace_or_404(db, workspace_id)
    return ingest_samples(db, workspace_id)


@router.get("/workspaces/{workspace_id}/documents", response_model=list[DocumentOut])
def list_documents(workspace_id: int, db: Session = Depends(get_db)) -> list[Document]:
    workspace_or_404(db, workspace_id)
    stmt = select(Document).where(Document.workspace_id == workspace_id).order_by(Document.created_at.desc())
    return list(db.scalars(stmt).all())


@router.delete(
    "/workspaces/{workspace_id}/documents/{document_id}",
    status_code=204,
    dependencies=[Depends(writes_allowed)],
)
def delete_document(workspace_id: int, document_id: int, db: Session = Depends(get_db)) -> None:
    document = db.get(Document, document_id)
    if not document or document.workspace_id != workspace_id:
        raise HTTPException(404, "Document not found")
    chunk_ids = select(Chunk.id).where(Chunk.document_id == document_id)
    db.execute(delete(ChunkEmbedding).where(ChunkEmbedding.chunk_id.in_(chunk_ids)))
    db.execute(delete(Chunk).where(Chunk.document_id == document_id))
    db.execute(delete(Memory).where(Memory.source_document_id == document_id))
    db.delete(document)
    db.commit()


@router.get("/workspaces/{workspace_id}/memories", response_model=list[MemoryOut])
def list_memories(workspace_id: int, db: Session = Depends(get_db)) -> list[Memory]:
    workspace_or_404(db, workspace_id)
    return list(
        db.scalars(select(Memory).where(Memory.workspace_id == workspace_id).order_by(Memory.id.desc())).all()
    )


@router.get("/workspaces/{workspace_id}/messages", response_model=list[MessageOut])
def list_messages(workspace_id: int, db: Session = Depends(get_db)) -> list[ChatMessage]:
    workspace_or_404(db, workspace_id)
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.workspace_id == workspace_id)
        .order_by(ChatMessage.id)
        .limit(100)
    )
    return list(db.scalars(stmt).all())


@router.get("/workspaces/{workspace_id}/stats")
def stats(workspace_id: int, db: Session = Depends(get_db)) -> dict[str, int]:
    workspace_or_404(db, workspace_id)

    def count(model: type) -> int:
        return (
            db.scalar(select(func.count()).select_from(model).where(model.workspace_id == workspace_id)) or 0
        )  # type: ignore[attr-defined]

    return {
        "documents": count(Document),
        "chunks": count(Chunk),
        "memories": count(Memory),
        "messages": count(ChatMessage),
    }


@router.get("/workspaces/{workspace_id}/search", response_model=list[SearchHit])
def search(workspace_id: int, q: str, db: Session = Depends(get_db)) -> list[SearchHit]:
    workspace_or_404(db, workspace_id)
    return [
        SearchHit(
            document_id=h.chunk.document_id,
            title=h.title,
            heading=h.chunk.heading,
            excerpt=h.chunk.text[:220],
            score=round(h.score, 3),
            matched_by=h.matched_by,
        )
        for h in search_chunks(db, workspace_id, q)
    ]


@router.post("/workspaces/{workspace_id}/chat", response_model=ChatResponse)
def chat(workspace_id: int, payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    workspace_or_404(db, workspace_id)
    items = build_context(search_chunks(db, workspace_id, payload.question, limit=8))
    answer = compose_answer(payload.question, items)
    db.add(ChatMessage(workspace_id=workspace_id, role="user", content=payload.question))
    db.add(ChatMessage(workspace_id=workspace_id, role="assistant", content=answer.text))
    db.commit()
    citations = [
        Citation(
            number=i.number,
            document_id=i.hit.chunk.document_id,
            title=i.hit.title,
            heading=i.hit.chunk.heading,
            chunk_id=i.hit.chunk.id,
            excerpt=i.hit.chunk.text[:260],
            score=round(i.hit.score, 3),
            cited=i.number in answer.cited,
        )
        for i in items
    ]
    return ChatResponse(
        answer=answer.text, mode=answer.mode, citations=citations, retrieval_count=len(citations)
    )
