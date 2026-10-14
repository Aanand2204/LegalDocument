"""User profile and account management routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, get_current_user, get_db
from app.database import repositories as repo
from app.governance import audit
from app.schemas.auth import (
    DeleteAccountRequest,
    ProfileUpdateRequest,
    UserOut,
    validate_account_fields,
)
from app.services import auth_service
from config import get_settings

router = APIRouter()


@router.get("/me", response_model=UserOut)
def me(current: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)):
    return repo.get_user(db, current.id)


@router.patch("/me", response_model=UserOut)
def update_profile(
    body: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
):
    user = repo.get_user(db, current.id)

    try:
        validate_account_fields(
            user.account_type, body.full_name, body.organization_name, body.organization_size
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc

    email_changed = body.email != user.email
    if email_changed or body.new_password:
        if not body.current_password or not auth_service.verify_password(
            body.current_password, user.password_hash
        ):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Current password is required and must be correct to change email or password",
            )

    if email_changed and repo.get_user_by_email(db, body.email) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")

    new_sec_answer_hash = (
        auth_service.hash_security_answer(body.security_answer)
        if body.security_answer and body.security_answer.strip()
        else None
    )

    user = repo.update_user_profile(
        db,
        user,
        email=body.email,
        full_name=body.full_name,
        phone_number=body.phone_number,
        organization_name=body.organization_name,
        organization_size=body.organization_size,
        new_password_hash=auth_service.hash_password(body.new_password) if body.new_password else None,
        security_question=body.security_question if body.security_question else None,
        security_answer_hash=new_sec_answer_hash,
    )
    audit.log_user_action(db, user=user.email, action="update_profile", resource=f"user:{user.id}")
    return user


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    body: DeleteAccountRequest,
    response: Response,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
):
    user = repo.get_user(db, current.id)
    if not auth_service.verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect password")

    audit.log_user_action(db, user=user.email, action="delete_account", resource=f"user:{user.id}")
    repo.delete_user(db, user)

    settings = get_settings()
    response.delete_cookie(settings.session_cookie_name, path="/")
