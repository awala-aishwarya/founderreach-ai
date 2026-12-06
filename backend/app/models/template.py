from sqlalchemy import String, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EmailTemplate(Base):
    __tablename__ = "email_templates"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )

    name: Mapped[str] = mapped_column(String(150))

    template_type: Mapped[str] = mapped_column(
        String(30), default="outreach"
    )

    subject_template: Mapped[str] = mapped_column(String(255))

    body_template: Mapped[str] = mapped_column(Text)

    is_default: Mapped[bool] = mapped_column(
        Boolean, default=False
    )