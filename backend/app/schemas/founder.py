from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.schemas.startup import StartupResponse


class FounderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    startup_id: int
    full_name: str
    role: str
    location: str
    bio: str

    education: list[Any]
    experience: list[Any]
    skills: list[str]
    interests: list[str]

    linkedin_url: str
    professional_url: str

    email: str | None = None
    email_status: str
    email_confidence: float
    email_source: str
    email_checked_at: datetime | None = None

    source_urls: list[str]


class FounderWithStartupResponse(FounderResponse):
    startup: StartupResponse


class FounderListResponse(BaseModel):
    items: list[FounderWithStartupResponse]
    total: int
    page: int
    page_size: int
    total_pages: int