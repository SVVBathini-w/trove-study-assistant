"""Ingestion orchestration: upload bytes -> searchable chunks.

Flow per file (synchronous per v1):
    1. Parse into per-page Documents (loaders)
    2. Chunk via recursive paragraph splitting (chunking)
    3. Persist chunk text + metadata to SQLite (for BM25 rebuilds + citations)
    4. Embed +  store vectors in Chroma (vector store)
    5. Record the Document row
After all files: invalidate the session's cached BM25 index so it rebuilds
with the new corpus in the next query.
"""

import logging
import uuid

from sqlalchemy.orm import Session as DBSession

from app.db.models import Chunk, Document as DocumentRow
from app.rag import bm25, vectorstore
from app.rag.chunking import chunk_documents
from app.rag.loaders import load_file

logger = logging.getLogger(__name__)


def ingest_file(
    session_id: str, data: bytes, filename: str, db: DBSession
) -> DocumentRow:
    """Ingest a single file and return its persisted Document row."""
    pages = load_file(data, filename)
    if not pages:
        raise ValueError(f"No extractable text found in {filename}")

    document_id = str(uuid.uuid4())
    chunks = chunk_documents(pages, document_id)
    if not chunks:
        raise ValueError(f"No chunks produced from {filename}")
    
    # Persist chunk text to SQLite (source of truth for BM25 + citation snippets).
    for c in chunks:
        db.add(
            Chunk(
                id=c.metadata["chunk_id"],
                session_id = session_id,
                document_id=document_id,
                filename=c.metadata["filename"],
                page=c.metadata["page"],
                content=c.page_content
            )
        )
    
    # Embed + store dense vectors.
    vectorstore.add_chunks(session_id, chunks)

    doc_row = DocumentRow(
        id=document_id,
        session_id=session_id,
        filename=filename,
        num_pages=len({p.metadata["page"] for p in pages}),
        num_chunks=len(chunks)
    )
    db.add(doc_row)
    db.commit()
    db.refresh(doc_row)

    logger.info(
        "ingested %s: pages=%d chunks=%d (session=%s)",
        filename,
        doc_row.num_pages,
        doc_row.num_chunks,
        session_id
    )
    return doc_row


def ingest_files(
        session_id: str, files: list[tuple[bytes, str]], db: DBSession
) -> list[DocumentRow]:
    """Ingest multiple files, then invalidate the BM25 cache once."""
    rows = [ingest_file(session_id, data, name, db) for data, name in files]
    bm25.invalidate(session_id)
    return rows
