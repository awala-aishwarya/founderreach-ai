from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User

from app.schemas.startup import (
    StartupResponse,
    StartupListResponse,
    StartupFiltersResponse,
)

from app.repositories.startup_repository import (
    list_startups,
    get_startup,
    get_startup_filters,
)


router = APIRouter(
    prefix="/startups",
    tags=["Startups"],
)


@router.get("", response_model=StartupListResponse)
def search_startups(
    search: str | None = Query(None, max_length=200),
    industry: str | None = None,
    city: str | None = None,
    funding_stage: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = list_startups(
        db=db,
        search=search,
        industry=industry,
        city=city,
        funding_stage=funding_stage,
        page=page,
        page_size=page_size,
    )

    return StartupListResponse(
        items=[
            StartupResponse.model_validate(item)
            for item in items
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size),
    )


@router.get(
    "/filters",
    response_model=StartupFiltersResponse,
)
def available_filters(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_startup_filters(db)


@router.get(
    "/{startup_id}",
    response_model=StartupResponse,
)
def startup_details(
    startup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    startup = get_startup(db, startup_id)

    if startup is None:
        raise HTTPException(
            status_code=404,
            detail="Startup not found",
        )

    return startup