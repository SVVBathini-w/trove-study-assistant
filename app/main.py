"""FastAPI application entrypoint."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import chat, documents, sessions
from app.core.logging import configure_logging
from app.db.database import init_db

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    init_db()
    logger.info("Study Assitant API started")
    yield
    logger.info("Study Assistant API shutting down")


app = FastAPI(
    title="Multi-document Study Assistant",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(sessions.router)
app.include_router(documents.router)
app.include_router(chat.router)

@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
