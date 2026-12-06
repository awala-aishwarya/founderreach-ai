from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.founder import Founder
from app.models.startup import Startup


def list_founders(
    db: Session,
    search: str | None = None,
    industry: str | None = None,
    city: str | None = None,
    startup_id: int | None = None,
    email_status: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    query = select(Founder, Startup).join(
        Startup,
        Founder.startup_id == Startup.id,
    )

    if search and search.strip():
        term = f"%{search.strip()}%"

        query = query.where(
            or_(
                Founder.full_name.ilike(term),
                Founder.role.ilike(term),
                Founder.bio.ilike(term),
                Startup.name.ilike(term),
                Startup.description.ilike(term),
                Startup.industry.ilike(term),
            )
        )

    if industry:
        query = query.where(
            func.lower(Startup.industry) == industry.lower()
        )

    if city:
        query = query.where(
            func.lower(Startup.city) == city.lower()
        )

    if startup_id is not None:
        query = query.where(
            Founder.startup_id == startup_id
        )

    if email_status:
        query = query.where(
            Founder.email_status == email_status
        )

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    ) or 0

    items = db.execute(
        query.order_by(
            Founder.full_name,
            Founder.id,
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return items, total


def get_founder(db: Session, founder_id: int):
    return db.get(Founder, founder_id)


def get_founder_with_startup(
    db: Session,
    founder_id: int,
):
    query = (
        select(Founder, Startup)
        .join(
            Startup,
            Founder.startup_id == Startup.id,
        )
        .where(Founder.id == founder_id)
    )

    return db.execute(query).first()