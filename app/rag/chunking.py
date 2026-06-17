"""Recursive paragraph chunking.

Uses LangChain's RecursiveCharacterTextSplitter with a seperator hierarchy
that prefers paragraph boundaries, then lines, then sentences, then words.
This keeps semantically coherent paragraphs intact where possible instead of
cutting at arbitrary fixed offsets.

Each input Document is a per-page, so produced chunks inherit {filename, page}.
A deterministic chunk_id is assigned per chunk and added to metadata.
"""

import hashlib

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import get_settings

settings = get_settings()

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap,
    # Paragraph -> line -> sentence -> word -> char
    separators=["\n\n", "\n", ". ", " ", ""],
    length_function=len
)


def _make_chunk_id(document_id: str, page: int, ordinal: int, text: str) -> str:
    """Stable, collision-resistant id derived from content + position."""
    h = hashlib.sha256(f"{document_id}:{page}:{ordinal}:{text}".encode()).hexdigest()
    return h[:32]


def chunk_documents(pages: list[Document], document_id: str) -> list[Document]:
    """Split per-page Documents into chunks with enriched metadata."""
    chunks: list[Document] = []
    ordinal = 0
    for page_doc in pages:
        for piece in _splitter.split_text(page_doc.page_content):
            piece = piece.strip()
            if not piece:
                continue
            page = page_doc.metadata.get("page", 1)
            chunk_id = _make_chunk_id(document_id, page, ordinal, piece)
            chunks.append(
                Document(
                    page_content=piece,
                    metadata={
                        "chunk_id": chunk_id,
                        "document_id": document_id,
                        "filename": page_doc.metadata.get("filename", ""),
                        "page": page
                    }
                )
            )
            ordinal += 1
    return chunks
