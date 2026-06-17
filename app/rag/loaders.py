"""Document loading: turn an uploaded file into per-page LangChain Documents.

Each returned Document carries metadata: {filename, page}. Page numbers are
1-indexed for human friendly citations. Text files are treated as single 
"page" (page=1)
"""

import io
import pypdf

from langchain_core.documents import Document


def load_pdf(data: bytes, filename: str) -> list[Document]:
    """Parse a PDF into one document per page."""
    reader = pypdf.PdfReader(io.BytesIO(data))
    docs: list[Document] = []
    for idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if not text.strip():
            continue    # skip empty / image-only pages
        docs.append(
            Document(
                page_content=text,
                metadata={"filename": filename, "page": idx}
            )
        )
    return docs


def load_text(data: bytes, filename: str) -> list[Document]:
    """Parse a plain text file into a single Document."""
    text = data.decode("utf-8", errors="replace")
    if not text.strip():
        return []
    return [Document(page_content=text, metadata={"filename": filename, "page": 1})]


def load_file(data: bytes, filename: str) -> list[Document]:
    """Dispatch on file extension."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return load_pdf(data, filename)
    if lower.endswith((".txt", ".md")):
        return load_text(data, filename)
    raise ValueError(f"Unsupported file type: {filename}")
