from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


PipelineStage = Literal[
    "contacted",
    "replied",
    "meeting_set",
    "completed",
    "opportunity",
]


class PipelineCreateRequest(BaseModel):

    founder_id: int = Field(gt=0)

    stage: PipelineStage = "contacted"

    notes: str = Field(
        default="",
        max_length=10000,
    )

    next_action: str = Field(
        default="",
        max_length=500,
    )

    next_action_due: datetime | None = None

    confirm_manual_record: Literal[True]


class PipelineUpdateRequest(BaseModel):

    stage: PipelineStage | None = None

    notes: str | None = Field(
        default=None,
        max_length=10000,
    )

    next_action: str | None = Field(
        default=None,
        max_length=500,
    )

    next_action_due: datetime | None = None


class PipelineResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    user_id: int
    founder_id: int

    stage: str
    notes: str
    next_action: str

    next_action_due: datetime | None

    status_history: list[dict[str, Any]]

    created_at: datetime
    updated_at: datetime

    founder_name: str
    founder_role: str
    startup_name: str
    startup_industry: str