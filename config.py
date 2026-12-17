"""Application configuration."""
from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import tempfile

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "LegalGuard AI"

    database_url: str = "sqlite:///./legalguard.db"

    # LLM provider — see llm/client.py.
    llm_provider: str = "mock"

    documents_dir: str = "./documents"

    # Governance thresholds — see governance/rules.py.
    risk_review_threshold: int = 61
    confidence_review_threshold: float = 0.75

    # Session settings — see services/auth_service.py and api/auth.py.
    session_cookie_name: str = "legalguard_session"
    session_inactivity_minutes: int = 180
    session_cookie_secure: bool = False

    # Logging — see app/logging_config.py.
    log_level: str = "INFO"

    @property
    def documents_path(self) -> Path:
        temp_docs = Path(tempfile.gettempdir()) / "documents"
        path = temp_docs if os.environ.get("VERCEL") and self.documents_dir == "./documents" else Path(self.documents_dir)
        try:
            path.mkdir(parents=True, exist_ok=True)
            return path
        except OSError:
            temp_docs.mkdir(parents=True, exist_ok=True)
            return temp_docs


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
