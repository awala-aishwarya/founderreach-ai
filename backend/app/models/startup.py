from datetime import datetime, timezone

from sqlalchemy import String, Text, JSON, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Startup(Base):
    __tablename__ = "startups"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(200), unique=True, index=True
    )

    website: Mapped[str] = mapped_column(
        String(500), default=""
    )

    domain: Mapped[str] = mapped_column(
        String(255), default="", index=True
    )

    description: Mapped[str] = mapped_column(Text, default="")

    industry: Mapped[str] = mapped_column(
        String(150), index=True
    )

    city: Mapped[str] = mapped_column(
        String(150), default="", index=True
    )

    country: Mapped[str] = mapped_column(
        String(100), default="India"
    )

    founded_year: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    funding_stage: Mapped[str] = mapped_column(
        String(100), default="Unknown"
    )

    company_size: Mapped[str] = mapped_column(
        String(100), default="Unknown"
    )

    technologies: Mapped[list] = mapped_column(
        JSON, default=list
    )

    tags: Mapped[list] = mapped_column(JSON, default=list)

    careers_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    source_urls: Mapped[list] = mapped_column(
        JSON, default=list
    )

    selection_reason: Mapped[str] = mapped_column(
        Text, default=""
    )

    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )