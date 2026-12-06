from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.startup import Startup


def list_startups(
    db: Session,
    search: str | None = None,
    industry: str | None = None,
    city: str | None = None,
    funding_stage: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    query = select(Startup)

    if search and search.strip():
        term = f"%{search.strip()}%"

        query = query.where(
            or_(
                Startup.name.ilike(term),
                Startup.description.ilike(term),
                Startup.industry.ilike(term),
                Startup.city.ilike(term),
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

    if funding_stage:
        query = query.where(
            func.lower(Startup.funding_stage)
            == funding_stage.lower()
        )

    total = db.scalar(
        select(func.count()).select_from(query.subquery())
    ) or 0

    items = db.scalars(
        query.order_by(Startup.name, Startup.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return items, total


def get_startup(db: Session, startup_id: int):
    return db.get(Startup, startup_id)


def get_startup_filters(db: Session):
    startups = db.scalars(select(Startup)).all()

    return {
        "industries": sorted({
            item.industry
            for item in startups
            if item.industry
        }),
        "cities": sorted({
            item.city
            for item in startups
            if item.city
        }),
        "funding_stages": sorted({
            item.funding_stage
            for item in startups
            if item.funding_stage
        }),
        "technologies": sorted({
            technology
            for item in startups
            for technology in (item.technologies or [])
        }),
    }