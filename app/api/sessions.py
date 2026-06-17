"""Session endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session as DBSession

from app.db.database import get_db
from app.db.models import Session as SessionRow
from app.schemas.api import SessionCreateResponse

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionCreateResponse, status_code=status.HTTP_201_CREATED)
def create_session(db: DBSession = Depends(get_db)) -> SessionCreateResponse:
    """Create a new isolated session and return its id."""
    session = SessionRow(id=str(uuid.uuid4()))
    db.add(session)
    db.commit()
    db.refresh(session)
    return SessionCreateResponse(session_id=session.id, created_at=session.created_at)
