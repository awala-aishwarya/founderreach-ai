from sqlalchemy import select

from app.models.outreach import (
    EmailDraft,
    OutreachEvent,
)


def get_draft(db, user_id, draft_id):

    return db.scalar(
        select(EmailDraft).where(
            EmailDraft.id == draft_id,
            EmailDraft.user_id == user_id,
        )
    )


def list_drafts(db, user_id, status=None):

    statement = select(EmailDraft).where(
        EmailDraft.user_id == user_id
    )

    if status:
        statement = statement.where(
            EmailDraft.status == status
        )

    statement = statement.order_by(
        EmailDraft.created_at.desc(),
        EmailDraft.id.desc(),
    )

    return list(db.scalars(statement).all())


def create_draft(db, user_id, founder_id, data):

    draft = EmailDraft(
        user_id=user_id,
        founder_id=founder_id,
        subject=data["subject"],
        body=data["body"],
        tone=data["tone"],
        draft_type=data["draft_type"],
        status="draft",
        personalization_evidence=data[
            "personalization_evidence"
        ],
        quality_checks=data["quality_checks"],
        version_history=[],
        version=1,
        attach_resume=False,
    )

    db.add(draft)
    db.commit()
    db.refresh(draft)

    return draft


def list_outreach_events(db, user_id):

    statement = (
        select(OutreachEvent)
        .where(
            OutreachEvent.user_id == user_id
        )
        .order_by(
            OutreachEvent.created_at.desc(),
            OutreachEvent.id.desc(),
        )
    )

    return list(db.scalars(statement).all())


def get_draft_events(db, user_id, draft_id):

    statement = (
        select(OutreachEvent)
        .where(
            OutreachEvent.user_id == user_id,
            OutreachEvent.draft_id == draft_id,
        )
        .order_by(
            OutreachEvent.created_at.desc()
        )
    )

    return list(db.scalars(statement).all())