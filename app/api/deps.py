"""Shared API dependencies."""

from fastapi import Depends, HTTPException, Path, status
from sqlalchemy.orm import Session as DBSession

from app.db.database import get_db
from app.db.models import Session as SessionRow


def get_valid_session(
    session_id: str = Path(..., description="Session UUID"),
    db: DBSession = Depends(get_db)
) -> SessionRow:
    """Resolve a session by id or 404. Returned object is the ORM row."""
    session = db.get(SessionRow, session_id)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found"
        )
    return session
