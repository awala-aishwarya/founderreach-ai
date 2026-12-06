from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User

from app.schemas.startup import StartupResponse

from app.schemas.founder import (
    FounderResponse,
    FounderWithStartupResponse,
    FounderListResponse,
)

from app.repositories.founder_repository import (
    list_founders,
    get_founder_with_startup,
)


router = APIRouter(
    prefix="/founders",
    tags=["Founders"],
)


def serialize_founder(founder, startup):
    founder_data = FounderResponse.model_validate(
        founder
    ).model_dump()

    return FounderWithStartupResponse(
        **founder_data,
        startup=StartupResponse.model_validate(startup),
    )


@router.get("", response_model=FounderListResponse)
def search_founders(
    search: str | None = Query(None, max_length=200),
    industry: str | None = None,
    city: str | None = None,
    startup_id: int | None = Query(None, ge=1),
    email_status: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items, total = list_founders(
        db=db,
        search=search,
        industry=industry,
        city=city,
        startup_id=startup_id,
        email_status=email_status,
        page=page,
        page_size=page_size,
    )

    return FounderListResponse(
        items=[
            serialize_founder(founder, startup)
            for founder, startup in items
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size),
    )


@router.get(
    "/{founder_id}",
    response_model=FounderWithStartupResponse,
)
def founder_details(
    founder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = get_founder_with_startup(
        db,
        founder_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Founder not found",
        )

    founder, startup = result

    return serialize_founder(founder, startup)


@router.get(
    "/{founder_id}/startup",
    response_model=StartupResponse,
)
def founder_startup(
    founder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = get_founder_with_startup(
        db,
        founder_id,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Founder not found",
        )

    _, startup = result

    return startup