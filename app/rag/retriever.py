"""Hybrid retrieval pipeline.

Steps:
    1. Dense Search (Chroma)    -> ranked list A
    2. Sparse Search (BM25)     -> ranked list B
    3. Reciprocal Rank Fusion   -> single fused, deduplicated candidate list
    4. Cohere rerank            -> final top-N most relevant chunks

RRF score for doc d: sum over lists L of 1 / (rrf_k + rank_L(d))
This needs no score normalization between dense distances and BM25 scores,
which is why it's preferred for fusing heterogenous rankers.
"""

import logging

import cohere
from langchain_core.documents import Document
from sqlalchemy.orm import Session as DBSession

from app.core.config import get_settings
from app.rag import bm25, vectorstore

logger = logging.getLogger(__name__)
settings = get_settings()

_cohere_client = cohere.ClientV2(api_key=settings.cohere_api_key)


def _reciprocal_rank_fusion(
    ranked_lists: list[list[Document]], k: int
) -> list[Document]:
    """Fuse multiple ranked lists into one using RRF, dedup by chunk_id."""
    scores: dict[str, float] = {}
    docs_by_id: dict[str, Document] = {}

    for ranked in ranked_lists:
        for rank, doc in enumerate(ranked):
            cid = doc.metadata.get("chunk_id")
            if cid is None:
                continue
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (settings.rrf_k + rank)
            docs_by_id.setdefault(cid, doc)
    
    ordered_ids = sorted(scores, key=scores.get, reverse=True)
    return [docs_by_id[cid] for cid in ordered_ids[:k]]


def _rerank(query: str, candidates: list[Document], top_n: int) -> list[Document]:
    """Cohere rerank over the fused candidate set."""
    if not candidates:
        return []
    texts = [c.page_content for c in candidates]
    result = _cohere_client.rerank(
        model=settings.cohere_rerank_model,
        query=query,
        documents=texts,
        top_n = min(top_n, len(texts))
    )
    reranked: list[Document] = []
    for item in result.results:
        reranked.append(candidates[item.index])
    return reranked


def hybrid_retrieve(session_id: str, query: str, db: DBSession) -> list[Document]:
    """Full hybrid + rerank pipeline for one query within a session."""
    dense = vectorstore.dense_search(session_id, query, settings.dense_top_k)
    sparse = bm25.sparse_search(session_id, query, settings.sparse_top_k, db)

    logger.info(
        "retrieval: dense=%d sparse=%d (session=%s)",
        len(dense),
        len(sparse),
        session_id
    )

    fused = _reciprocal_rank_fusion([dense, sparse], settings.fused_top_k)
    if not fused:
        return []

    final = _rerank(query, fused, settings.rerank_top_n)
    logger.info("retrieval: fused=%d final=%d", len(fused), len(final))
    return final
