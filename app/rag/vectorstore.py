"""Dense vector store backed by a persistent ChromaDB.

All sessions share a single Chroma collection; isolation is enforced by a
`session_id` field in each chunk's metadata and a matching `where` filter at
query time. This avoids creating/destroying a collection per session while 
keeping documents strictly scoped.
"""

from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings

settings = get_settings()

COLLECTION_NAME = "study_assistant"


@lru_cache
def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.openai_api_key
    )


@lru_cache
def get_vectorstore() -> Chroma:
    """Singleton persistent Chroma Store."""
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(settings.chroma_dir)
    )


def add_chunks(session_id: str, chunks: list[Document]) -> None:
    """Embed and store chunks, tagging each with the owning session_id."""
    if not chunks:
        return
    store = get_vectorstore()
    ids = [c.metadata["chunk_id"] for c in chunks]
    # Inject session_id into metadata for scoped retrieval.
    for c in chunks:
        c.metadata["session_id"] = session_id
    store.add_documents(documents=chunks, ids=ids)


def dense_search(session_id: str, query: str, k: int) -> list[Document]:
    """Similarity search restricted to a single session."""
    store = get_vectorstore()
    return store.similarity_search(
        query=query,
        k=k,
        filter={"session_id": session_id}
    )
