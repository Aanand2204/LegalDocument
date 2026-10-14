from __future__ import annotations

import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.services.auth_service import MAX_PASSWORD_BYTES

AccountType = Literal["individual", "organization"]
OrganizationSize = Literal["1-10", "11-50", "51-200", "200+"]


def validate_account_fields(
    account_type: AccountType,
    full_name: str | None,
    organization_name: str | None,
    organization_size: OrganizationSize | None,
) -> None:
    """Validate account fields for registration and profile updates."""

    if account_type == "individual":
        if not full_name or not full_name.strip():
            raise ValueError("full_name is required for individual accounts")
    else:
        if not organization_name or not organization_name.strip():
            raise ValueError("organization_name is required for organization accounts")
        if organization_size is None:
            raise ValueError("organization_size is required for organization accounts")


SECURITY_QUESTIONS: list[str] = [
    "What was the name of your first school?",
    "What is your mother's maiden name?",
    "What city were you born in?",
    "What was the make of your first car?",
    "What was your childhood nickname?",
    "What is your favorite book or movie?",
]


class RegisterRequest(BaseModel):
    account_type: AccountType
    email: EmailStr
    password: str = Field(min_length=8, max_length=MAX_PASSWORD_BYTES)
    full_name: str | None = None
    phone_number: str | None = None
    organization_name: str | None = None
    organization_size: OrganizationSize | None = None
    security_question: str = Field(min_length=3, max_length=255)
    security_answer: str = Field(min_length=1, max_length=255)

    @model_validator(mode="after")
    def _check_required_fields(self) -> RegisterRequest:
        validate_account_fields(
            self.account_type, self.full_name, self.organization_name, self.organization_size
        )
        return self


class ProfileUpdateRequest(BaseModel):
    email: EmailStr
    full_name: str | None = None
    phone_number: str | None = None
    organization_name: str | None = None
    organization_size: OrganizationSize | None = None
    security_question: str | None = None
    security_answer: str | None = None
    current_password: str | None = None
    new_password: str | None = Field(default=None, min_length=8, max_length=MAX_PASSWORD_BYTES)


class DeleteAccountRequest(BaseModel):
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_BYTES)


class ForgotPasswordQuestionRequest(BaseModel):
    email: EmailStr


class ForgotPasswordQuestionResponse(BaseModel):
    email: EmailStr
    security_question: str


class VerifySecurityAnswerRequest(BaseModel):
    email: EmailStr
    security_answer: str = Field(min_length=1, max_length=255)


class VerifySecurityAnswerResponse(BaseModel):
    valid: bool
    message: str
    reset_token: str | None = None


class ResetPasswordWithQuestionRequest(BaseModel):
    email: EmailStr
    security_answer: str | None = None
    reset_token: str | None = None
    new_password: str = Field(min_length=8, max_length=MAX_PASSWORD_BYTES)

    @model_validator(mode="after")
    def _check_verification_proof(self) -> ResetPasswordWithQuestionRequest:
        if not self.security_answer and not self.reset_token:
            raise ValueError("Either security_answer or reset_token must be provided")
        return self


class ResetPasswordResponse(BaseModel):
    message: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    account_type: AccountType
    full_name: str | None
    phone_number: str | None
    organization_name: str | None
    organization_size: OrganizationSize | None
    security_question: str | None = None
    created_at: dt.datetime
