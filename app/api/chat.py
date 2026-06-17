"""Chat endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.api.deps import get_valid_session
from app.db.database import get_db
from app.db.models import Session as SessionRow
from app.schemas.api import ChatRequest, ChatResponse
from app.services import chat_service

router = APIRouter(prefix="/sessions/{session_id}/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    session: SessionRow = Depends(get_valid_session),
    db: DBSession = Depends(get_db)
) -> ChatResponse:
    """Ask a question across the session's documents with conversation memory."""
    answer_text, citations = chat_service.answer(session.id, payload.question, db)
    return ChatResponse(
        session_id=session.id,
        answer=answer_text,
        citations=citations
    )
