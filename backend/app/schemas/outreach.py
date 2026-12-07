from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


EmailTone = Literal[
    "professional",
    "friendly",
    "concise",
]

DraftType = Literal[
    "outreach",
    "follow_up",
    "thank_you",
]


class DraftGenerateRequest(BaseModel):

    founder_id: int = Field(gt=0)
    tone: EmailTone = "professional"
    draft_type: DraftType = "outreach"


class DraftUpdateRequest(BaseModel):

    subject: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )

    body: str | None = Field(
        default=None,
        min_length=1,
        max_length=20000,
    )


class DraftRegenerateRequest(BaseModel):

    tone: EmailTone = "professional"


class DraftApprovalRequest(BaseModel):

    confirm: Literal[True]


class DraftSendRequest(BaseModel):

    confirm: Literal[True]


class DraftResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    user_id: int
    founder_id: int

    subject: str
    body: str

    draft_type: str
    tone: str
    status: str

    personalization_evidence: list[dict[str, Any]]
    quality_checks: dict[str, Any]

    version_history: list[dict[str, Any]]
    version: int

    attach_resume: bool

    scheduled_at: datetime | None
    approved_at: datetime | None
    created_at: datetime


class DraftListResponse(BaseModel):

    items: list[DraftResponse]
    total: int


class OutreachEventResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    user_id: int
    draft_id: int

    recipient: str
    event_type: str
    is_test: bool
    details: str

    created_at: datetime