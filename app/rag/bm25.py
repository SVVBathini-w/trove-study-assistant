"""Sparse retrieval via BM25.

Chroma is dense-only, so we maintain a separate in-process BM25 index per
session. The chunk corpus is persisted is SQLite (chunks table), so the index 
can be rebuilt after a restart without re-parsing PDFs

The index is cached in a module-level dict keyed by session_id and invalidated
whenever new documents are ingested for that session (see invalidate()).
Thread-safety: a simple lock guards cache mutation, which is sufficient for the 
synchronous v1 workload.
"""

import threading

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from sqlalchemy.orm import Session as DBSession

from app.db.models import Chunk

_cache: dict[str, BM25Retriever] = {}
_lock = threading.Lock()


def invalidate(session_id: str) -> None:
    """Drop the cached index for a session (call after the new ingestion)."""
    with _lock:
        _cache.pop(session_id, None)


def _build_from_db(session_id: str, db: DBSession) -> BM25Retriever | None:
    rows = (
        db.query(Chunk)
        .filter(Chunk.session_id == session_id)
        .order_by(Chunk.id)
        .all()
    )
    if not rows:
        return None
    docs = [
        Document(
            page_content=row.content,
            metadata={
                "chunk_id": row.id,
                "document_id": row.document_id,
                "filename":row.filename,
                "page": row.page,
                "session_id": session_id
            }
        )
        for row in rows
    ]
    return BM25Retriever.from_documents(docs)


def sparse_search(
    session_id: str, query: str, k: int, db: DBSession
) -> list[Document]:
    """Return up to k BM25 matches for the query within a session."""
    with _lock:
        retriever = _cache.get(session_id)
        if retriever is None:
            retriever = _build_from_db(session_id, db)
            if retriever is None:
                return []
            _cache[session_id] = retriever
        retriever.k = k
    return retriever.invoke(query)
