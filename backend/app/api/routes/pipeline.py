from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.models.founder import Founder
from app.models.startup import Startup
from app.models.pipeline import PipelineRecord
from app.models.outreach import EmailDraft, OutreachEvent

from app.schemas.pipeline import (
    PipelineCreateRequest,
    PipelineUpdateRequest,
    PipelineResponse,
)


router = APIRouter(
    prefix="/pipeline",
    tags=["Outreach Pipeline"],
)


STAGES = [
    "contacted",
    "replied",
    "meeting_set",
    "completed",
    "opportunity",
]


def utc_now():
    return datetime.now(timezone.utc)


def get_record(db, user_id, record_id):

    record = db.scalar(
        select(PipelineRecord).where(
            PipelineRecord.id == record_id,
            PipelineRecord.user_id == user_id,
        )
    )

    if record is None:

        raise HTTPException(
            status_code=404,
            detail="Pipeline record not found.",
        )

    return record


def serialize_record(db, record):

    founder = db.get(
        Founder,
        record.founder_id,
    )

    startup = db.get(
        Startup,
        founder.startup_id,
    )

    return PipelineResponse(
        id=record.id,
        user_id=record.user_id,
        founder_id=record.founder_id,
        stage=record.stage,
        notes=record.notes,
        next_action=record.next_action,
        next_action_due=record.next_action_due,
        status_history=record.status_history or [],
        created_at=record.created_at,
        updated_at=record.updated_at,
        founder_name=founder.full_name,
        founder_role=founder.role,
        startup_name=startup.name,
        startup_industry=startup.industry,
    )


@router.get("")
def list_pipeline(
    stage: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    statement = select(PipelineRecord).where(
        PipelineRecord.user_id == current_user.id
    )

    if stage:

        if stage not in STAGES:

            raise HTTPException(
                status_code=422,
                detail="Invalid pipeline stage.",
            )

        statement = statement.where(
            PipelineRecord.stage == stage
        )

    statement = statement.order_by(
        PipelineRecord.updated_at.desc()
    )

    records = db.scalars(statement).all()

    return {
        "items": [
            serialize_record(db, record)
            for record in records
        ],
        "total": len(records),
        "stages": STAGES,
    }


@router.get("/summary")
def pipeline_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    records = db.scalars(
        select(PipelineRecord).where(
            PipelineRecord.user_id == current_user.id
        )
    ).all()

    drafts = db.scalars(
        select(EmailDraft).where(
            EmailDraft.user_id == current_user.id
        )
    ).all()

    events = db.scalars(
        select(OutreachEvent).where(
            OutreachEvent.user_id == current_user.id
        )
    ).all()

    stage_counts = {
        stage: 0
        for stage in STAGES
    }

    for record in records:

        if record.stage in stage_counts:
            stage_counts[record.stage] += 1

    activity = {}

    for event in events:

        day = event.created_at.date().isoformat()

        activity[day] = activity.get(day, 0) + 1

    return {
        "total_tracked": len(records),
        "stage_counts": stage_counts,
        "total_drafts": len(drafts),
        "pending_drafts": sum(
            draft.status == "draft"
            for draft in drafts
        ),
        "approved_drafts": sum(
            draft.status == "approved"
            for draft in drafts
        ),
        "simulated_deliveries": sum(
            event.event_type == "simulated_send"
            for event in events
        ),
        "test_emails_sent": sum(
            event.event_type == "test_sent"
            for event in events
        ),
        "failed_deliveries": sum(
            event.event_type == "delivery_failed"
            for event in events
        ),
        "activity": [
            {
                "date": day,
                "count": count,
            }
            for day, count in sorted(activity.items())
        ],
        "founder_emails_sent_by_app": 0,
        "pipeline_source": "Manually recorded interactions",
        "activity_source": "Test and simulated outreach events",
    }


@router.post(
    "",
    response_model=PipelineResponse,
    status_code=201,
)
def create_pipeline_record(
    payload: PipelineCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    founder = db.get(
        Founder,
        payload.founder_id,
    )

    if founder is None:

        raise HTTPException(
            status_code=404,
            detail="Founder not found.",
        )

    existing = db.scalar(
        select(PipelineRecord).where(
            PipelineRecord.user_id == current_user.id,
            PipelineRecord.founder_id == payload.founder_id,
        )
    )

    if existing:

        raise HTTPException(
            status_code=409,
            detail="Founder is already in your pipeline.",
        )

    record = PipelineRecord(
        user_id=current_user.id,
        founder_id=payload.founder_id,
        stage=payload.stage,
        notes=payload.notes,
        next_action=payload.next_action,
        next_action_due=payload.next_action_due,
        status_history=[
            {
                "from": None,
                "to": payload.stage,
                "timestamp": utc_now().isoformat(),
                "source": "manual",
            }
        ],
    )

    db.add(record)

    try:

        db.commit()

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Founder is already in your pipeline.",
        )

    db.refresh(record)

    return serialize_record(db, record)


@router.get(
    "/{record_id}",
    response_model=PipelineResponse,
)
def pipeline_details(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    record = get_record(
        db,
        current_user.id,
        record_id,
    )

    return serialize_record(db, record)


@router.patch(
    "/{record_id}",
    response_model=PipelineResponse,
)
def update_pipeline_record(
    record_id: int,
    payload: PipelineUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    record = get_record(
        db,
        current_user.id,
        record_id,
    )

    changes = payload.model_dump(
        exclude_unset=True
    )

    new_stage = changes.get("stage")

    if new_stage and new_stage != record.stage:

        history = list(
            record.status_history or []
        )

        history.append({
            "from": record.stage,
            "to": new_stage,
            "timestamp": utc_now().isoformat(),
            "source": "manual",
        })

        record.status_history = history

    for key, value in changes.items():

        if value is None and key != "next_action_due":
            continue

        setattr(record, key, value)

    record.updated_at = utc_now()

    db.commit()
    db.refresh(record)

    return serialize_record(db, record)


@router.delete("/{record_id}")
def delete_pipeline_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    record = get_record(
        db,
        current_user.id,
        record_id,
    )

    db.delete(record)
    db.commit()

    return {
        "message": "Pipeline record removed successfully."
    }