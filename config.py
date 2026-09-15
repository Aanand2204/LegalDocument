"""Application configuration."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "LegalGuard AI"

    database_url: str

    @field_validator("database_url")
    @classmethod
    def _require_postgres(cls, v: str) -> str:
        if not v.startswith("postgresql"):
            raise ValueError(
                "DATABASE_URL must point to a Postgres (Aiven) database — "
                "SQLite/local databases are not supported"
            )
        return v

    llm_provider: str = "mock"

    documents_dir: str = "./documents"

    risk_review_threshold: int = 61
    confidence_review_threshold: float = 0.75

    # Opaque tokens, not JWTs -- no signing secret needed.
    session_cookie_name: str = "legalguard_session"
    # Sliding deadline, pushed forward on each request.
    session_inactivity_minutes: int = 180
    session_cookie_secure: bool = False

    log_level: str = "INFO"

    @property
    def documents_path(self) -> Path:
        path = Path(self.documents_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
