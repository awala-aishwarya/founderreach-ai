from datetime import datetime, timezone

from sqlalchemy import String, Text, JSON, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        index=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(150), default=""
    )

    headline: Mapped[str] = mapped_column(
        String(255), default=""
    )

    location: Mapped[str] = mapped_column(
        String(150), default=""
    )

    summary: Mapped[str] = mapped_column(Text, default="")

    education: Mapped[list] = mapped_column(JSON, default=list)
    experience: Mapped[list] = mapped_column(JSON, default=list)
    skills: Mapped[list] = mapped_column(JSON, default=list)
    projects: Mapped[list] = mapped_column(JSON, default=list)
    interests: Mapped[list] = mapped_column(JSON, default=list)

    target_roles: Mapped[list] = mapped_column(JSON, default=list)
    preferred_locations: Mapped[list] = mapped_column(
        JSON, default=list
    )
    preferred_industries: Mapped[list] = mapped_column(
        JSON, default=list
    )

    work_mode: Mapped[str] = mapped_column(
        String(50), default="flexible"
    )

    github_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    linkedin_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    portfolio_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    resume_path: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    resume_text: Mapped[str] = mapped_column(Text, default="")

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )