from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class WorkspaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    created_at: datetime


class IngestRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1, max_length=500_000)
    source_type: str = "note"


class IngestResult(BaseModel):
    document_id: int
    chunks_created: int
    memories_extracted: int


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    source_type: str
    created_at: datetime


class SearchHit(BaseModel):
    document_id: int
    title: str
    heading: str
    excerpt: str
    score: float
    matched_by: str = "keyword"  # keyword | semantic | both


class Citation(BaseModel):
    number: int
    document_id: int
    title: str
    heading: str
    chunk_id: int
    excerpt: str
    score: float
    cited: bool  # whether the answer actually references this source


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    answer: str
    mode: str
    citations: list[Citation]
    retrieval_count: int


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: str
    content: str
    created_at: datetime


class MemoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    kind: str
    content: str
    source_document_id: int | None
