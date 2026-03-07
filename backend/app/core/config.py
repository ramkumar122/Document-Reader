from functools import lru_cache
from pydantic import BaseModel
import os


class Settings(BaseModel):
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    secret_key: str = os.getenv("SECRET_KEY", "change-this-in-production")
    access_token_expire_minutes: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"),
    )

    db_user: str = os.getenv("POSTGRES_USER", "rag_user")
    db_password: str = os.getenv("POSTGRES_PASSWORD", "rag_password")
    db_host: str = os.getenv("POSTGRES_HOST", "localhost")
    db_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    db_name: str = os.getenv("POSTGRES_DB", "rag_db")

    storage_dir: str = os.getenv("STORAGE_DIR", "/app/storage")
    upload_dir: str = os.getenv("UPLOAD_DIR", "/app/storage/uploads")

    cors_origins: list[str] = os.getenv(
        "API_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")

    llm_provider: str = os.getenv("LLM_PROVIDER", "stub")
    embeddings_provider: str = os.getenv("EMBEDDINGS_PROVIDER", "stub")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    google_api_key: str | None = os.getenv("GOOGLE_API_KEY")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    gemini_embedding_model: str = os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        "models/text-embedding-004",
    )

    @property
    def sync_db_uri(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
