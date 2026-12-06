from datetime import datetime, timezone

from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    first_name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    consent_accepted: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    is_demo: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    theme: Mapped[str] = mapped_column(
        String(20), default="light"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )