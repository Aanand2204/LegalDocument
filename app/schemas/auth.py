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
    """Shared by RegisterRequest (as a model_validator) and the profile-update
    endpoint (called directly, since account_type there comes from the DB
    row rather than the request body)."""
    if account_type == "individual":
        if not full_name or not full_name.strip():
            raise ValueError("full_name is required for individual accounts")
    else:
        if not organization_name or not organization_name.strip():
            raise ValueError("organization_name is required for organization accounts")
        if organization_size is None:
            raise ValueError("organization_size is required for organization accounts")


class RegisterRequest(BaseModel):
    account_type: AccountType
    email: EmailStr
    password: str = Field(min_length=8, max_length=MAX_PASSWORD_BYTES)
    full_name: str | None = None
    phone_number: str | None = None
    organization_name: str | None = None
    organization_size: OrganizationSize | None = None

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
    current_password: str | None = None
    new_password: str | None = Field(default=None, min_length=8, max_length=MAX_PASSWORD_BYTES)


class DeleteAccountRequest(BaseModel):
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_BYTES)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    account_type: AccountType
    full_name: str | None
    phone_number: str | None
    organization_name: str | None
    organization_size: OrganizationSize | None
    created_at: dt.datetime
