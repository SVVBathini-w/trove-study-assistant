"""Pydantic request/response models for the API layer."""

from datetime import datetime

from pydantic import BaseModel, Field


class SessionCreateResponse(BaseModel):
    session_id: str
    created_at: datetime


class DocumentInfo(BaseModel):
    id: str
    filename: str
    num_pages: int
    num_chunks: int


class DocumentUploadResponse(BaseModel):
    session_id: str
    documents: list[DocumentInfo]


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)


class Citation(BaseModel):
    filename: str
    page: int
    chunk_id: str
    snippet: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[Citation]
