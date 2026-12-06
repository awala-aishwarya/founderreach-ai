from datetime import datetime

from pydantic import BaseModel, ConfigDict


class StartupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    website: str
    domain: str
    description: str
    industry: str
    city: str
    country: str
    founded_year: int | None = None
    funding_stage: str
    company_size: str
    technologies: list[str]
    tags: list[str]
    careers_url: str
    source_urls: list[str]
    selection_reason: str
    last_verified_at: datetime | None = None


class StartupListResponse(BaseModel):
    items: list[StartupResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class StartupFiltersResponse(BaseModel):
    industries: list[str]
    cities: list[str]
    funding_stages: list[str]
    technologies: list[str]