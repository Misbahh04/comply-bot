from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "ComplyBot - Policy Compliance Assistant"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # LLM settings
    LLM_PROVIDER: Literal["gemini", "openai", "ollama"] = "gemini"
    LLM_MODEL: str = "gemini-3.5-flash-lite"
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Embeddings & Reranking
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    # Storage paths
    DATA_DIR: Path = Path("../data")
    UPLOAD_DIR: Path = Path("../data/uploads")
    VECTORDB_DIR: Path = Path("../data/vectordb")
    METADATA_FILE: Path = Path("../data/metadata.json")

    # Retrieval & Compliance thresholds
    TOP_K_RETRIEVAL: int = 12
    TOP_K_RERANK: int = 5
    MIN_RELEVANCE_SCORE: float = 0.25

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    def ensure_directories(self) -> None:
        """Create required local storage directories if they do not exist."""
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.VECTORDB_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
