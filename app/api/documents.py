"""Document upload + synchronous ingestion endpoint."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session as DBSession

from app.api.deps import get_valid_session
from app.core.config import get_settings
from app.db.database import get_db
from app.db.models import Session as SessionRow
from app.schemas.api import DocumentInfo, DocumentUploadResponse
from app.services import ingestion

router = APIRouter(prefix="/sessions/{session_id}/documents", tags=["documents"])

settings = get_settings()
_ALLOWED_EXT = (".pdf", ".txt", ".md")


@router.post("", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(
    files: list[UploadFile] = File(...),
    session: SessionRow = Depends(get_valid_session),
    db: DBSession = Depends(get_db)
) -> DocumentUploadResponse:
    """Upload one or more files and ingest them into the session's index."""
    max_bytes = settings.max_upload_mb * 1024 * 1024
    payloads: list[tuple[bytes, str]] = []

    for upload in files:
        name = upload.filename or "unnamed"
        if not name.lower().endswith(_ALLOWED_EXT):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {name}, Allowed: {_ALLOWED_EXT}"
            )
        data = await upload.read()
        if len(data) > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"{name} exceeds {settings.max_upload_mb} MB limit"
            )
        payloads.append((data, name))
    
    try:
        rows = ingestion.ingest_files(session.id, payloads, db)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    
    return DocumentUploadResponse(
        session_id=session.id,
        documents=[
            DocumentInfo(
                id=r.id,
                filename=r.filename,
                num_pages=r.num_pages,
                num_chunks=r.num_chunks
            )
            for r in rows
        ]
    )
