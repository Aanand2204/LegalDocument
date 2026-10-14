"""User and session queries."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import User, UserSession
from app.database.repositories._shared import persist


def create_user(
    db: Session,
    *,
    email: str,
    password_hash: str,
    account_type: str,
    full_name: str | None = None,
    phone_number: str | None = None,
    organization_name: str | None = None,
    organization_size: str | None = None,
    security_question: str | None = None,
    security_answer_hash: str | None = None,
) -> User:
    return persist(
        db,
        User(
            email=email,
            password_hash=password_hash,
            account_type=account_type,
            full_name=full_name,
            phone_number=phone_number,
            organization_name=organization_name,
            organization_size=organization_size,
            security_question=security_question,
            security_answer_hash=security_answer_hash,
        ),
    )


def get_user_by_email(db: Session, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return db.scalars(stmt).first()


def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def update_user_profile(
    db: Session,
    user: User,
    *,
    email: str,
    full_name: str | None,
    phone_number: str | None,
    organization_name: str | None,
    organization_size: str | None,
    new_password_hash: str | None = None,
    security_question: str | None = None,
    security_answer_hash: str | None = None,
) -> User:
    user.email = email
    user.full_name = full_name
    user.phone_number = phone_number
    user.organization_name = organization_name
    user.organization_size = organization_size
    if new_password_hash is not None:
        user.password_hash = new_password_hash
    if security_question is not None:
        user.security_question = security_question
    if security_answer_hash is not None:
        user.security_answer_hash = security_answer_hash
    return persist(db, user)


def reset_user_password(db: Session, user: User, new_password_hash: str) -> None:
    user.password_hash = new_password_hash
    db.commit()


def revoke_all_user_sessions(db: Session, user_id: int) -> None:
    stmt = select(UserSession).where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
    now = dt.datetime.now(dt.UTC)
    for session in db.scalars(stmt).all():
        session.revoked_at = now
    db.commit()


def delete_user(db: Session, user: User) -> None:
    db.delete(user)
    db.commit()


def create_session(db: Session, *, user_id: int, token_hash: str, ttl_minutes: int) -> UserSession:
    session = UserSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=dt.datetime.now(dt.UTC) + dt.timedelta(minutes=ttl_minutes),
    )
    return persist(db, session)


def get_valid_session(db: Session, token_hash: str) -> UserSession | None:
    stmt = select(UserSession).where(UserSession.token_hash == token_hash)
    session = db.scalars(stmt).first()
    if session is None or session.revoked_at is not None:
        return None
    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=dt.UTC)
    if expires_at < dt.datetime.now(dt.UTC):
        return None
    return session



def touch_session(db: Session, session: UserSession, *, ttl_minutes: int) -> None:
    session.expires_at = dt.datetime.now(dt.UTC) + dt.timedelta(minutes=ttl_minutes)
    db.commit()


def revoke_session(db: Session, token_hash: str) -> None:
    stmt = select(UserSession).where(UserSession.token_hash == token_hash)
    session = db.scalars(stmt).first()
    if session is not None and session.revoked_at is None:
        session.revoked_at = dt.datetime.now(dt.UTC)
        db.commit()
