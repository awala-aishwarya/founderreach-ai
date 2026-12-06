from datetime import datetime, timezone

from sqlalchemy import String, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Meeting(Base):
    __tablename__ = "meetings"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )

    founder_id: Mapped[int] = mapped_column(
        ForeignKey("founders.id", ondelete="RESTRICT"),
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255))

    meeting_type: Mapped[str] = mapped_column(
        String(50), default="networking"
    )

    start_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    end_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    timezone_name: Mapped[str] = mapped_column(
        String(100), default="Asia/Kolkata"
    )

    meeting_url: Mapped[str] = mapped_column(
        String(500), default=""
    )

    status: Mapped[str] = mapped_column(
        String(30), default="booked"
    )

    preparation_notes: Mapped[str] = mapped_column(
        Text, default=""
    )

    outcome_notes: Mapped[str] = mapped_column(
        Text, default=""
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )