from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
)


class RegisterRequest(BaseModel):
    first_name: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^\s*\S.*$",
    )

    email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128,
    )

    consent_accepted: Literal[True]


class LoginRequest(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128,
    )


class UserResponse(BaseModel):
    id: int
    first_name: str
    email: str
    consent_accepted: bool
    is_demo: bool
    theme: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdateRequest(BaseModel):
    first_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        pattern=r"^\s*\S.*$",
    )

    theme: Literal["light", "dark"] | None = None


class DeleteAccountRequest(BaseModel):
    confirm: Literal[True]

    password: str | None = Field(
        default=None,
        max_length=128,
    )