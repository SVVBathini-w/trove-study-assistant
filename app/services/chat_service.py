"""Chat orchestration: question -> grounded answer + citations

Flow:
    1. Load prior chat history from SQLite.
    2. Contextualize the question into a standalone query (history-aware).
    3. Hybrid retrieve (dense + sparse + RRF + Cohere Rerank)
    4. Synthesize a grounded answer.
    5. Persist the human + AI turns.
    6. Build citation objects from the retrieved chunks.
"""

import logging

from sqlalchemy.orm import Session as DBSession

from app.db.models import ChatMessage
from app.rag import chain, retriever
from app.schemas.api import Citation

logger = logging.getLogger(__name__)

_SNIPPET_LEN = 420


def _load_history(session_id: str, db: DBSession):
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id)
        .all()
    )
    return chain.to_messages([(r.role, r.content) for r in rows])


def _persist_turn(session_id: str, question: str, answer: str, db: DBSession) -> None:
    db.add(ChatMessage(session_id=session_id, role="human", content=question))
    db.add(ChatMessage(session_id=session_id, role="ai", content=answer))
    db.commit()


def answer(session_id: str, question: str, db: DBSession) -> tuple[str, list[Citation]]:
    history = _load_history(session_id, db)

    standalone = chain.contextualize_question(question, history)
    logger.info("standalone query: %s", standalone)

    docs = retriever.hybrid_retrieve(session_id, standalone, db)
    answer_text = chain.answer_question(question, docs, history)

    _persist_turn(session_id, question, answer_text, db)

    citations = [
        Citation(
            filename=d.metadata.get("filename", "?"),
            page=int(d.metadata.get("page", "0")),
            chunk_id=d.metadata.get("chunk_id", ""),
            snippet=d.page_content[:_SNIPPET_LEN].strip()
        )
        for d in docs
    ]
    return answer_text, citations
