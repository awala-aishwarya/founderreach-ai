from datetime import datetime, timezone

from sqlalchemy import (
    String, Text, JSON, ForeignKey,
    DateTime, Integer, Boolean
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EmailDraft(Base):
    __tablename__ = "email_drafts"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )

    founder_id: Mapped[int] = mapped_column(
        ForeignKey("founders.id", ondelete="RESTRICT"),
        index=True,
    )

    subject: Mapped[str] = mapped_column(String(255))
    body: Mapped[str] = mapped_column(Text)

    draft_type: Mapped[str] = mapped_column(
        String(30), default="outreach"
    )

    tone: Mapped[str] = mapped_column(
        String(30), default="professional"
    )

    status: Mapped[str] = mapped_column(
        String(30), default="draft", index=True
    )

    personalization_evidence: Mapped[list] = mapped_column(
        JSON, default=list
    )

    quality_checks: Mapped[dict] = mapped_column(
        JSON, default=dict
    )

    version_history: Mapped[list] = mapped_column(
        JSON, default=list
    )

    version: Mapped[int] = mapped_column(Integer, default=1)

    attach_resume: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    scheduled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )


class OutreachEvent(Base):
    __tablename__ = "outreach_events"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )

    draft_id: Mapped[int] = mapped_column(
        ForeignKey("email_drafts.id", ondelete="CASCADE"),
        index=True,
    )

    recipient: Mapped[str] = mapped_column(
        String(255), default=""
    )

    event_type: Mapped[str] = mapped_column(
        String(50), index=True
    )

    is_test: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    details: Mapped[str] = mapped_column(Text, default="")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )