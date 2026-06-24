"""Application configuration, loaded from environment variables / .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project Root: three levels up from this file (app/core/config.py -> app -> root)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Central settings object. Values come from environment or a .env file"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # --- API Keys ---
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    cohere_api_key: str = Field(..., alias="COHERE_API_KEY")

    # --- Model choices ---
    llm_model: str = Field("gpt-4o-mini", alias="LLM_MODEL")
    embedding_model: str = Field("text-embedding-3-small", alias="EMBEDDING_MODEL")
    cohere_rerank_model: str = Field("rerank-v3.5", alias="COHERE_RERANK_MODEL")

    # ---Storage paths ---
    data_dir: Path = Field(BASE_DIR / "data", alias="DATA_DIR")

    # --- Retrieval Tuning ---
    chunk_size: int = Field(1000, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(150, alias="CHUNK_OVERLAP")
    dense_top_k: int = Field(20, alias="DENSE_TOP_K")
    sparse_top_k: int = Field(20, alias="SPARSE_TOP_K")
    rrf_k: int = Field(60, alias="RRF_K")
    fused_top_k: int = Field(20, alias="FUSED_TOP_K")
    rerank_top_n: int = Field(5, alias="RERANK_TOP_N")

    # --- Upload limits ---
    max_upload_mb: int = Field(25, alias="MAX_UPLOAD_MB")

    # --- CORS ---
    cors_origins: list[str] = Field(
        default=["http://localhost:5173", "http://127.0.0.1:5173"],
        alias="CORS_ORIGINS"
    )

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "app.db"

    @property
    def sqlite_url(self) -> Path:
        return f"sqlite:///{self.sqlite_path}"


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor so the .env is parsed only once."""
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)
    return settings
