from fastapi import (
    APIRouter,
    Depends,
    Query,
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User

from app.schemas.outreach import (
    DraftGenerateRequest,
    DraftUpdateRequest,
    DraftRegenerateRequest,
    DraftApprovalRequest,
    DraftSendRequest,
    DraftResponse,
    DraftListResponse,
    OutreachEventResponse,
)

from app.repositories.outreach_repository import (
    list_drafts,
    list_outreach_events,
    get_draft_events,
)

from app.services.outreach_service import (
    require_draft,
    generate_draft,
    update_draft,
    regenerate_draft,
    approve_draft,
    delete_draft,
    send_approved_draft,
)

from app.services.email_delivery import (
    get_delivery_configuration,
)


router = APIRouter(
    prefix="/outreach",
    tags=["Outreach"],
)


@router.get("/configuration")
def delivery_configuration(
    current_user: User = Depends(get_current_user),
):

    return get_delivery_configuration()


@router.post(
    "/drafts/generate",
    response_model=DraftResponse,
    status_code=201,
)
def generate(
    payload: DraftGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return generate_draft(
        db,
        current_user.id,
        payload.founder_id,
        tone=payload.tone,
        draft_type=payload.draft_type,
    )


@router.get(
    "/drafts",
    response_model=DraftListResponse,
)
def drafts(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    items = list_drafts(
        db,
        current_user.id,
        status,
    )

    return {
        "items": items,
        "total": len(items),
    }


@router.get(
    "/drafts/{draft_id}",
    response_model=DraftResponse,
)
def draft_details(
    draft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return require_draft(
        db,
        current_user.id,
        draft_id,
    )


@router.patch(
    "/drafts/{draft_id}",
    response_model=DraftResponse,
)
def edit(
    draft_id: int,
    payload: DraftUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return update_draft(
        db,
        current_user.id,
        draft_id,
        payload.model_dump(
            exclude_unset=True,
            exclude_none=True,
        ),
    )


@router.post(
    "/drafts/{draft_id}/regenerate",
    response_model=DraftResponse,
)
def regenerate(
    draft_id: int,
    payload: DraftRegenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return regenerate_draft(
        db,
        current_user.id,
        draft_id,
        payload.tone,
    )


@router.post(
    "/drafts/{draft_id}/approve",
    response_model=DraftResponse,
)
def approve(
    draft_id: int,
    payload: DraftApprovalRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return approve_draft(
        db,
        current_user.id,
        draft_id,
    )


@router.post("/drafts/{draft_id}/send")
def send(
    draft_id: int,
    payload: DraftSendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return send_approved_draft(
        db,
        current_user,
        draft_id,
    )


@router.delete("/drafts/{draft_id}")
def remove(
    draft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return delete_draft(
        db,
        current_user.id,
        draft_id,
    )


@router.get(
    "/events",
    response_model=list[OutreachEventResponse],
)
def events(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return list_outreach_events(
        db,
        current_user.id,
    )


@router.get(
    "/drafts/{draft_id}/events",
    response_model=list[OutreachEventResponse],
)
def draft_events(
    draft_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    require_draft(
        db,
        current_user.id,
        draft_id,
    )

    return get_draft_events(
        db,
        current_user.id,
        draft_id,
    )