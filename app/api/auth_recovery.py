"""Security question and password recovery routes."""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.database import repositories as repo
from app.governance import audit
from app.schemas.auth import (
    SECURITY_QUESTIONS,
    ForgotPasswordQuestionRequest,
    ForgotPasswordQuestionResponse,
    ResetPasswordResponse,
    ResetPasswordWithQuestionRequest,
    VerifySecurityAnswerRequest,
    VerifySecurityAnswerResponse,
)
from app.services import auth_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/security-questions", response_model=list[str])
def get_security_questions() -> list[str]:
    """Returns the list of standard security questions for account recovery."""
    return SECURITY_QUESTIONS


@router.post("/forgot-password/question", response_model=ForgotPasswordQuestionResponse)
def get_user_security_question(body: ForgotPasswordQuestionRequest, db: Session = Depends(get_db)):
    user = repo.get_user_by_email(db, body.email)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No account found with this email address")
    if not user.security_question or not user.security_answer_hash:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "No security question was configured for this account. Please contact support or register.",
        )
    return ForgotPasswordQuestionResponse(email=user.email, security_question=user.security_question)


@router.post("/forgot-password/verify", response_model=VerifySecurityAnswerResponse)
def verify_user_security_answer(body: VerifySecurityAnswerRequest, db: Session = Depends(get_db)):
    user = repo.get_user_by_email(db, body.email)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No account found with this email address")
    if not user.security_answer_hash:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "No security question was configured for this account.",
        )
    if not auth_service.verify_security_answer(body.security_answer, user.security_answer_hash):
        logger.warning("wrong security answer attempt for %s", body.email)
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Wrong answer to the security question. Please try again.",
        )
    reset_token = auth_service.generate_reset_token(user.email)
    return VerifySecurityAnswerResponse(
        valid=True,
        message="Security question verified successfully.",
        reset_token=reset_token,
    )


@router.post("/forgot-password/reset", response_model=ResetPasswordResponse)
def reset_password_with_security_question(
    body: ResetPasswordWithQuestionRequest, db: Session = Depends(get_db)
):
    user = repo.get_user_by_email(db, body.email)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No account found with this email address")
    if not user.security_answer_hash:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "No security question was configured for this account.",
        )

    is_verified = False
    if body.reset_token:
        is_verified = auth_service.verify_reset_token(body.email, body.reset_token)
    elif body.security_answer:
        is_verified = auth_service.verify_security_answer(body.security_answer, user.security_answer_hash)

    if not is_verified:
        logger.warning("failed password reset attempt (unverified) for %s", body.email)
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Wrong answer to the security question. Please try again.",
        )

    new_hash = auth_service.hash_password(body.new_password)
    repo.reset_user_password(db, user, new_hash)
    repo.revoke_all_user_sessions(db, user.id)
    audit.log_user_action(db, user=user.email, action="forgot_password_reset", resource=f"user:{user.id}")
    return ResetPasswordResponse(
        message="Your password has been successfully reset. You can now sign in with your new password."
    )
