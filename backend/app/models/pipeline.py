from datetime import datetime, timezone

from sqlalchemy import (
    String, Text, JSON, ForeignKey,
    DateTime, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PipelineRecord(Base):
    __tablename__ = "pipeline_records"

    __table_args__ = (
        UniqueConstraint(
            "user_id", "founder_id",
            name="uq_user_founder_pipeline"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )

    founder_id: Mapped[int] = mapped_column(
        ForeignKey("founders.id", ondelete="RESTRICT"),
        index=True,
    )

    stage: Mapped[str] = mapped_column(
        String(50), default="contacted", index=True
    )

    notes: Mapped[str] = mapped_column(Text, default="")

    next_action: Mapped[str] = mapped_column(
        String(500), default=""
    )

    next_action_due: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    status_history: Mapped[list] = mapped_column(
        JSON, default=list
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )