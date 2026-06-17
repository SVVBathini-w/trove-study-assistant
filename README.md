# Multi-Document Study Assistant — Backend

Advanced RAG backend: upload multiple documents, ask questions across all of
them with conversation memory, and get answers with source citations.

## Architecture

```
Upload ─► loaders ─► recursive paragraph chunking ─► SQLite (chunk text)
                                                  └─► Chroma (dense vectors)

Chat ─► load history ─► contextualize question (history-aware)
     ─► hybrid retrieve ─┬─ dense (Chroma)
                         ├─ sparse (BM25, rebuilt from SQLite)
                         ├─ Reciprocal Rank Fusion
                         └─ Cohere rerank ─► top-N
     ─► answer (LLM, grounded + cited) ─► persist turn ─► citations
```

- **LLM / embeddings:** OpenAI (`gpt-4o-mini`, `text-embedding-3-small`)
- **Vector store:** ChromaDB (persistent, one collection, session-scoped via metadata)
- **Sparse:** BM25 in-process, cached per session, rebuilt from SQLite after restart
- **Rerank:** Cohere (`rerank-v3.5`)
- **History + chunk corpus:** SQLite via SQLAlchemy
- **Isolation:** every chunk, vector, and message is scoped to a `session_id`

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill in OPENAI_API_KEY and COHERE_API_KEY
```

## Run

```bash
uvicorn app.main:app --reload
```

Interactive docs at http://127.0.0.1:8000/docs

## API flow

1. **Create a session**
   ```bash
   curl -X POST http://127.0.0.1:8000/sessions
   # -> {"session_id": "<uuid>", "created_at": "..."}
   ```

2. **Upload documents** (multiple allowed; .pdf, .txt, .md)
   ```bash
   curl -X POST http://127.0.0.1:8000/sessions/<uuid>/documents \
     -F "files=@a.pdf" -F "files=@b.pdf"
   ```

3. **Chat**
   ```bash
   curl -X POST http://127.0.0.1:8000/sessions/<uuid>/chat \
     -H "Content-Type: application/json" \
     -d '{"question": "Compare the two papers methods sections."}'
   ```

## Notes / v1 scope

- Ingestion is synchronous.
- BM25 index is in-memory per session, rebuilt lazily from SQLite (survives restarts without re-parsing PDFs).
- No auth — sessions are unguessable UUIDs but not access-controlled.
```