from collections import Counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_current_user

from app.models.user import User
from app.models.founder import Founder
from app.models.startup import Startup

from app.schemas.email_verification import (
    EmailVerificationSummary,
    FounderEmailResponse,
    CompanyContactResponse,
)

from app.services.email_discovery import (
    load_email_evidence,
    find_founder_evidence,
    get_company_contacts,
    validate_evidence_record,
)


router = APIRouter(
    prefix="/email-verification",
    tags=["Email Verification"],
)


@router.get(
    "/summary",
    response_model=EmailVerificationSummary,
)
def get_verification_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    founders = db.scalars(
        select(Founder)
    ).all()

    total = len(founders)

    counts = Counter(
        founder.email_status
        for founder in founders
    )

    with_email = sum(
        bool(founder.email)
        for founder in founders
    )

    supported = sum(
        bool(founder.email)
        and founder.email_status in {
            "published",
            "domain_validated",
        }
        for founder in founders
    )

    coverage = (
        round(supported / total * 100, 2)
        if total
        else 0.0
    )

    records = load_email_evidence()

    valid_records = [
        record
        for record in records
        if not validate_evidence_record(record)
    ]

    return EmailVerificationSummary(
        total_founders=total,
        founders_with_email=with_email,
        source_backed_emails=supported,
        email_coverage=coverage,
        status_counts=dict(counts),
        evidence_records=len(valid_records),
        mailbox_verified_count=0,
    )


@router.get(
    "/founders/{founder_id}",
    response_model=FounderEmailResponse,
)
def get_founder_email_verification(
    founder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    row = db.execute(
        select(Founder, Startup)
        .join(
            Startup,
            Founder.startup_id == Startup.id,
        )
        .where(Founder.id == founder_id)
    ).first()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Founder not found.",
        )

    founder, startup = row

    records = load_email_evidence()

    evidence = find_founder_evidence(
        founder_name=founder.full_name,
        startup_name=startup.name,
        records=records,
    )

    return FounderEmailResponse(
        founder_id=founder.id,
        founder_name=founder.full_name,
        startup_name=startup.name,
        email=founder.email,
        email_status=founder.email_status,
        email_confidence=founder.email_confidence,
        email_source=founder.email_source,
        email_checked_at=founder.email_checked_at,
        mailbox_verified=False,
        evidence=evidence,
        limitations=[
            "Confidence scores are heuristic evidence indicators.",
            "DNS and MX records do not verify individual mailboxes.",
            "Published addresses require source attribution.",
            "Unknown email addresses are not guessed.",
        ],
    )


@router.get(
    "/startups/{startup_id}/contacts",
    response_model=CompanyContactResponse,
)
def get_startup_contacts(
    startup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    startup = db.get(
        Startup,
        startup_id,
    )

    if startup is None:
        raise HTTPException(
            status_code=404,
            detail="Startup not found.",
        )

    records = load_email_evidence()

    contacts = get_company_contacts(
        startup_name=startup.name,
        records=records,
    )

    return CompanyContactResponse(
        startup_id=startup.id,
        startup_name=startup.name,
        contacts=contacts,
        total_contacts=len(contacts),
    )