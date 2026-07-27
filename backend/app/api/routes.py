from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import ChatMessage, Chunk, Document, Memory, Workspace
from app.schemas.api import ChatRequest, ChatResponse, Citation, IngestRequest, WorkspaceCreate, WorkspaceOut
from app.services.answer import compose_answer
from app.services.chunker import chunk_text
from app.services.memory import extract_memories
from app.services.retrieval import search_chunks

router = APIRouter(prefix="/api")


def workspace_or_404(db: Session, workspace_id: int) -> Workspace:
    workspace = db.get(Workspace, workspace_id)
    if not workspace: raise HTTPException(404, "Workspace not found")
    return workspace


@router.get("/health")
def health(): return {"status": "ok"}


@router.get("/workspaces", response_model=list[WorkspaceOut])
def list_workspaces(db: Session = Depends(get_db)):
    return db.scalars(select(Workspace).order_by(Workspace.created_at)).all()


@router.post("/workspaces", response_model=WorkspaceOut, status_code=201)
def create_workspace(payload: WorkspaceCreate, db: Session = Depends(get_db)):
    workspace = Workspace(name=payload.name)
    db.add(workspace); db.commit(); db.refresh(workspace)
    return workspace


@router.post("/workspaces/{workspace_id}/documents", status_code=201)
def ingest_document(workspace_id: int, payload: IngestRequest, db: Session = Depends(get_db)):
    workspace_or_404(db, workspace_id)
    document = Document(workspace_id=workspace_id, title=payload.title, content=payload.content, source_type=payload.source_type)
    db.add(document); db.flush()
    chunks = chunk_text(payload.content)
    db.add_all([Chunk(workspace_id=workspace_id, document_id=document.id, ordinal=i, text=text) for i, text in enumerate(chunks)])
    memory_count = extract_memories(db, workspace_id, document.id, payload.content)
    db.commit()
    return {"document_id": document.id, "chunks_created": len(chunks), "memories_extracted": memory_count}


@router.get("/workspaces/{workspace_id}/documents")
def list_documents(workspace_id: int, db: Session = Depends(get_db)):
    workspace_or_404(db, workspace_id)
    return db.scalars(select(Document).where(Document.workspace_id == workspace_id).order_by(Document.created_at.desc())).all()


@router.get("/workspaces/{workspace_id}/stats")
def stats(workspace_id: int, db: Session = Depends(get_db)):
    workspace_or_404(db, workspace_id)
    count = lambda model: db.scalar(select(func.count()).select_from(model).where(model.workspace_id == workspace_id)) or 0
    return {"documents": count(Document), "chunks": count(Chunk), "memories": count(Memory), "messages": count(ChatMessage)}


@router.get("/workspaces/{workspace_id}/search")
def search(workspace_id: int, q: str, db: Session = Depends(get_db)):
    workspace_or_404(db, workspace_id)
    return [{"title": title, "excerpt": chunk.text[:220], "score": round(score, 3), "document_id": chunk.document_id} for score, chunk, title in search_chunks(db, workspace_id, q)]


@router.post("/workspaces/{workspace_id}/chat", response_model=ChatResponse)
def chat(workspace_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    workspace_or_404(db, workspace_id)
    db.add(ChatMessage(workspace_id=workspace_id, role="user", content=payload.question))
    retrieved = search_chunks(db, workspace_id, payload.question)
    answer = compose_answer(payload.question, retrieved)
    db.add(ChatMessage(workspace_id=workspace_id, role="assistant", content=answer)); db.commit()
    citations = [Citation(document_id=chunk.document_id, title=title, chunk_id=chunk.id, excerpt=chunk.text[:240], score=round(score, 3)) for score, chunk, title in retrieved]
    return ChatResponse(answer=answer, citations=citations, retrieval_count=len(citations))
