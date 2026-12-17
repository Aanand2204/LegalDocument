"""SQLAlchemy engine/session setup."""
from __future__ import annotations

from collections.abc import Generator
import logging
import os
from pathlib import Path
import tempfile
import threading

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from config import get_settings


class Base(DeclarativeBase):
    pass


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    if os.environ.get("VERCEL") and url.startswith("sqlite:///./"):
        db_name = url[len("sqlite:///./") :] or "legalguard.db"
        temp_db = Path(tempfile.gettempdir()) / db_name
        logging.getLogger(__name__).warning(
            "Using ephemeral SQLite at %s on Vercel; set DATABASE_URL to PostgreSQL for persistence.",
            temp_db,
        )
        return f"sqlite:///{temp_db.as_posix()}"
    return url


def _make_engine():
    settings = get_settings()
    url = _normalize_database_url(settings.database_url)
    if url.startswith("sqlite:"):
        return create_engine(url, connect_args={"check_same_thread": False})
    kwargs: dict = {"connect_args": {"connect_timeout": 10}}
    if os.environ.get("VERCEL"):
        kwargs["poolclass"] = NullPool
    return create_engine(url, **kwargs)


engine = _make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
_init_lock = threading.Lock()
_db_initialized = False


def ensure_init_db() -> None:
    global _db_initialized
    if _db_initialized:
        return
    with _init_lock:
        if not _db_initialized:
            init_db()
            _db_initialized = True


def init_db() -> None:
    from sqlalchemy import inspect, text

    from app.database import models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    # Lightweight migration: ensure security_question and security_answer_hash exist on users table
    with engine.begin() as conn:
        inspector = inspect(conn)
        if "users" in inspector.get_table_names():
            columns = {col["name"] for col in inspector.get_columns("users")}
            if "security_question" not in columns:
                conn.execute(text("ALTER TABLE users ADD COLUMN security_question VARCHAR(255)"))
            if "security_answer_hash" not in columns:
                conn.execute(text("ALTER TABLE users ADD COLUMN security_answer_hash VARCHAR(255)"))


def get_db() -> Generator[Session, None, None]:
    ensure_init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
