from datetime import datetime

from sqlalchemy import (
    String, Text, JSON, ForeignKey,
    Float, DateTime, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Founder(Base):
    __tablename__ = "founders"

    __table_args__ = (
        UniqueConstraint(
            "startup_id", "full_name",
            name="uq_startup_founder"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    startup_id: Mapped[int] = mapped_column(
        ForeignKey("startups.id", ondelete="CASCADE"),
        index=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(150), index=True
    )

    role: Mapped[str] = mapped_column(String(150))

    location: Mapped[str] = mapped_column(
        String(150), default=""
    )

    bio: Mapped[str] = mapped_column(Text, default="")

    education: Mapped[list] = mapped_column(JSON, default=list)
    experience: Mapped[list] = mapped_column(JSON, default=list)
    skills: Mapped[list] = mapped_column(JSON, default=list)
    interests: Mapped[list] = mapped_column(JSON, default=list)

    linkedin_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    professional_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    email: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    email_status: Mapped[str] = mapped_column(
        String(50), default="unknown"
    )

    email_confidence: Mapped[float] = mapped_column(
        Float, default=0.0
    )

    email_source: Mapped[str] = mapped_column(
        String(500), default=""
    )

    email_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    source_urls: Mapped[list] = mapped_column(
        JSON, default=list
    )