"""
Central application configuration.
All values are overridable via environment variables (see .env.example).
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- App ---
    APP_NAME: str = "EKIP - Enterprise Knowledge Intelligence Platform"
    ENV: str = "development"
    DEBUG: bool = True
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # --- Auth ---
    JWT_SECRET: str = "change-me-in-production-please"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8  # 8 hours

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg2://ekip:ekip@localhost:5432/ekip"

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- Qdrant ---
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = "https://f9aa5d93-c94b-4330-9809-784d4e22b09a.eu-west-1-0.aws.cloud.qdrant.io"
    QDRANT_COLLECTION: str = "ekip_chunks"

    # --- MinIO / S3 ---
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "ekipadmin"
    MINIO_SECRET_KEY: str = "ekipadmin123"
    MINIO_BUCKET: str = "ekip-documents"
    MINIO_SECURE: bool = False

    # --- Embeddings ---
    # Small, CPU-friendly by default. Swap to BAAI/bge-large-en-v1.5 if you have a GPU.
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-small-en-v1.5"
    EMBEDDING_DIMENSIONS: int = 384

    # --- LLM (pluggable: OpenAI-compatible endpoint) ---
    # Works with OpenAI, Ollama (http://localhost:11434/v1), Groq, or any
    # OpenAI-compatible /chat/completions endpoint.
    LLM_API_BASE: str = "http://localhost:11434/v1"
    LLM_API_KEY: str = "ollama"
    LLM_MODEL: str = "llama3"
    LLM_TIMEOUT_SECONDS: int = 60

    # --- Retrieval ---
    RETRIEVAL_TOP_K: int = 6
    RETRIEVAL_CONFIDENCE_THRESHOLD: float = 0.45
    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 120

    # --- Rate limiting ---
    RATE_LIMIT_DEFAULT: str = "60/minute"


@lru_cache
def get_settings() -> Settings:
    return Settings()
