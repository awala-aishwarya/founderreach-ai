from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class ProfileEntry(BaseModel):
    description: str = Field(
        min_length=1,
        max_length=2000,
    )


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(
        default=None, max_length=150
    )

    headline: str | None = Field(
        default=None, max_length=200
    )

    location: str | None = Field(
        default=None, max_length=150
    )

    summary: str | None = Field(
        default=None, max_length=5000
    )

    education: list[ProfileEntry] | None = None
    experience: list[ProfileEntry] | None = None
    projects: list[ProfileEntry] | None = None

    skills: list[str] | None = None
    interests: list[str] | None = None

    target_roles: list[str] | None = None
    preferred_locations: list[str] | None = None
    preferred_industries: list[str] | None = None

    work_mode: Literal[
        "remote",
        "onsite",
        "hybrid",
        "flexible",
    ] | None = None

    github_url: str | None = Field(
        default=None, max_length=500
    )

    linkedin_url: str | None = Field(
        default=None, max_length=500
    )

    portfolio_url: str | None = Field(
        default=None, max_length=500
    )


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int

    full_name: str
    headline: str
    location: str
    summary: str

    education: list[dict]
    experience: list[dict]
    projects: list[dict]

    skills: list[str]
    interests: list[str]

    target_roles: list[str]
    preferred_locations: list[str]
    preferred_industries: list[str]

    work_mode: str

    github_url: str
    linkedin_url: str
    portfolio_url: str

    updated_at: datetime


class ProfileStatusResponse(BaseModel):
    completion_percentage: int
    completed_fields: list[str]
    missing_fields: list[str]
    has_resume: bool
    ready_for_matching: bool


class ResumeUploadResponse(BaseModel):
    message: str
    filename: str
    extracted_text_length: int
    extracted_profile: dict
    warnings: list[str]