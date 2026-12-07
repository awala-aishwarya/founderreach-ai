from datetime import datetime, timezone

from fastapi import HTTPException

from sqlalchemy import select

from app.models.founder import Founder
from app.models.startup import Startup
from app.models.pipeline import PipelineRecord

from app.repositories.profile_repository import (
    get_or_create_profile,
)

from app.repositories.outreach_repository import (
    create_draft,
    get_draft,
)

from app.services.email_generation import (
    generate_personalized_email,
)

from app.services.email_quality import (
    evaluate_email_quality,
)


def utc_now():

    return datetime.now(timezone.utc)


def require_draft(db, user_id, draft_id):

    draft = get_draft(
        db,
        user_id,
        draft_id,
    )

    if draft is None:
        raise HTTPException(
            status_code=404,
            detail="Draft not found.",
        )

    return draft


def get_founder_context(db, founder_id):

    founder = db.get(
        Founder,
        founder_id,
    )

    if founder is None:
        raise HTTPException(
            status_code=404,
            detail="Founder not found.",
        )

    startup = db.get(
        Startup,
        founder.startup_id,
    )

    if startup is None:
        raise HTTPException(
            status_code=404,
            detail="Startup not found.",
        )

    return founder, startup


def require_editable(draft):

    if draft.status not in {
        "draft",
        "approved",
    }:

        raise HTTPException(
            status_code=409,
            detail="This draft can no longer be edited.",
        )


def validate_draft_type(
    db,
    user_id,
    founder_id,
    draft_type,
):

    if draft_type == "outreach":
        return

    record = db.scalar(
        select(PipelineRecord).where(
            PipelineRecord.user_id == user_id,
            PipelineRecord.founder_id == founder_id,
        )
    )

    if record is None:
        raise HTTPException(
            status_code=409,
            detail=(
                "Record the corresponding real interaction "
                "before creating this draft type."
            ),
        )

    if draft_type == "follow_up":

        allowed = {
            "contacted",
            "replied",
            "meeting_set",
            "completed",
            "opportunity",
        }

    else:

        allowed = {
            "completed",
        }

    if record.stage not in allowed:
        raise HTTPException(
            status_code=409,
            detail="The current pipeline stage does not support this draft type.",
        )


def generate_draft(
    db,
    user_id,
    founder_id,
    tone="professional",
    draft_type="outreach",
):

    founder, startup = get_founder_context(
        db,
        founder_id,
    )

    profile = get_or_create_profile(
        db,
        user_id,
    )

    if not (
        profile.skills
        or profile.experience
        or profile.interests
    ):

        raise HTTPException(
            status_code=400,
            detail="Complete your candidate profile first.",
        )

    validate_draft_type(
        db,
        user_id,
        founder_id,
        draft_type,
    )

    data = generate_personalized_email(
        profile,
        founder,
        startup,
        tone=tone,
        draft_type=draft_type,
    )

    data["quality_checks"] = evaluate_email_quality(
        subject=data["subject"],
        body=data["body"],
        founder_name=founder.full_name,
        startup_name=startup.name,
        evidence=data["personalization_evidence"],
    )

    return create_draft(
        db,
        user_id,
        founder_id,
        data,
    )


def save_version(draft):

    history = list(
        draft.version_history or []
    )

    history.append({
        "version": draft.version,
        "subject": draft.subject,
        "body": draft.body,
        "tone": draft.tone,
        "status": draft.status,
        "personalization_evidence": (
            draft.personalization_evidence or []
        ),
        "saved_at": utc_now().isoformat(),
    })

    draft.version_history = history[-20:]
    draft.version += 1


def refresh_quality(draft, founder, startup):

    draft.quality_checks = evaluate_email_quality(
        subject=draft.subject,
        body=draft.body,
        founder_name=founder.full_name,
        startup_name=startup.name,
        evidence=draft.personalization_evidence,
    )


def reset_approval(draft):

    draft.status = "draft"
    draft.approved_at = None


def update_draft(
    db,
    user_id,
    draft_id,
    changes,
):

    draft = require_draft(
        db,
        user_id,
        draft_id,
    )

    require_editable(draft)

    changes = {
        key: value
        for key, value in changes.items()
        if key in {"subject", "body"}
        and value is not None
    }

    if not changes:
        return draft

    for value in changes.values():

        if not value.strip():
            raise HTTPException(
                status_code=422,
                detail="Draft content cannot be blank.",
            )

    save_version(draft)

    for key, value in changes.items():
        setattr(draft, key, value.strip())

    reset_approval(draft)

    founder, startup = get_founder_context(
        db,
        draft.founder_id,
    )

    refresh_quality(
        draft,
        founder,
        startup,
    )

    db.commit()
    db.refresh(draft)

    return draft


def regenerate_draft(
    db,
    user_id,
    draft_id,
    tone,
):

    draft = require_draft(
        db,
        user_id,
        draft_id,
    )

    require_editable(draft)

    founder, startup = get_founder_context(
        db,
        draft.founder_id,
    )

    validate_draft_type(
        db,
        user_id,
        draft.founder_id,
        draft.draft_type,
    )

    profile = get_or_create_profile(
        db,
        user_id,
    )

    data = generate_personalized_email(
        profile,
        founder,
        startup,
        tone=tone,
        draft_type=draft.draft_type,
    )

    save_version(draft)

    draft.subject = data["subject"]
    draft.body = data["body"]
    draft.tone = data["tone"]

    draft.personalization_evidence = data[
        "personalization_evidence"
    ]

    reset_approval(draft)

    refresh_quality(
        draft,
        founder,
        startup,
    )

    db.commit()
    db.refresh(draft)

    return draft


def approve_draft(db, user_id, draft_id):

    draft = require_draft(
        db,
        user_id,
        draft_id,
    )

    require_editable(draft)

    founder, startup = get_founder_context(
        db,
        draft.founder_id,
    )

    refresh_quality(
        draft,
        founder,
        startup,
    )

    if not draft.quality_checks[
        "ready_for_review"
    ]:

        raise HTTPException(
            status_code=422,
            detail={
                "message": "Resolve email quality issues first.",
                "warnings": draft.quality_checks[
                    "warnings"
                ],
            },
        )

    draft.status = "approved"
    draft.approved_at = utc_now()

    db.commit()
    db.refresh(draft)

    return draft


def delete_draft(db, user_id, draft_id):

    draft = require_draft(
        db,
        user_id,
        draft_id,
    )

    require_editable(draft)

    db.delete(draft)
    db.commit()

    return {
        "message": "Draft deleted successfully."
    }
def send_approved_draft(
    db,
    user,
    draft_id,
):

    from sqlalchemy import update

    from app.models.outreach import (
        EmailDraft,
        OutreachEvent,
    )

    from app.services.email_delivery import (
        deliver_test_email,
        EmailDeliveryError,
    )

    draft = require_draft(
        db,
        user.id,
        draft_id,
    )

    if (
        draft.status != "approved"
        or draft.approved_at is None
    ):

        raise HTTPException(
            status_code=409,
            detail=(
                "Only approved drafts can be sent. "
                "Duplicate delivery is blocked."
            ),
        )

    founder, startup = get_founder_context(
        db,
        draft.founder_id,
    )

    refresh_quality(
        draft,
        founder,
        startup,
    )

    if not draft.quality_checks[
        "ready_for_review"
    ]:

        raise HTTPException(
            status_code=422,
            detail="Draft quality checks failed.",
        )

    # Reserve the draft before attempting delivery.
    # Prevent concurrent duplicate send requests.

    result = db.execute(
        update(EmailDraft)
        .where(
            EmailDraft.id == draft_id,
            EmailDraft.user_id == user.id,
            EmailDraft.status == "approved",
            EmailDraft.version == draft.version,
        )
        .values(status="sending")
    )

    if result.rowcount != 1:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Draft is no longer available for sending.",
        )

    db.commit()

    try:

        delivery = deliver_test_email(
            subject=draft.subject,
            body=draft.body,
            founder_name=founder.full_name,
            startup_name=startup.name,
            simulate=user.is_demo,
        )

    except EmailDeliveryError as exc:

        draft.status = "delivery_failed"

        event = OutreachEvent(
            user_id=user.id,
            draft_id=draft.id,
            recipient="test-delivery",
            event_type="delivery_failed",
            is_test=True,
            details=str(exc),
        )

        db.add(event)
        db.commit()

        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    draft.status = (
        "simulated"
        if delivery["mode"] == "simulation"
        else "test_sent"
    )

    event = OutreachEvent(
        user_id=user.id,
        draft_id=draft.id,
        recipient=delivery["recipient"],
        event_type=delivery["event_type"],
        is_test=True,
        details=delivery["message"],
    )

    db.add(event)
    db.commit()

    db.refresh(draft)
    db.refresh(event)

    return {
        "draft_id": draft.id,
        "status": draft.status,
        "event_id": event.id,
        **delivery,
    }