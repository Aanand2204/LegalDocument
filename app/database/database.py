"""SQLAlchemy engine/session setup."""
from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import get_settings


class Base(DeclarativeBase):
    pass


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def _make_engine():
    settings = get_settings()
    return create_engine(_normalize_database_url(settings.database_url))


engine = _make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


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
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
