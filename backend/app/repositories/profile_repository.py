from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.profile import CandidateProfile


def get_profile(db: Session, user_id: int):
    return db.scalar(
        select(CandidateProfile).where(
            CandidateProfile.user_id == user_id
        )
    )


def get_or_create_profile(
    db: Session,
    user_id: int,
):
    profile = get_profile(db, user_id)

    if profile is None:
        profile = CandidateProfile(
            user_id=user_id,
        )

        db.add(profile)
        db.commit()
        db.refresh(profile)

    return profile


def update_profile(
    db: Session,
    user_id: int,
    data: dict,
):
    profile = get_or_create_profile(
        db,
        user_id,
    )

    allowed_fields = {
        "full_name",
        "headline",
        "location",
        "summary",
        "education",
        "experience",
        "projects",
        "skills",
        "interests",
        "target_roles",
        "preferred_locations",
        "preferred_industries",
        "work_mode",
        "github_url",
        "linkedin_url",
        "portfolio_url",
    }

    for field, value in data.items():
        if field in allowed_fields and value is not None:
            setattr(profile, field, value)

    profile.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(profile)

    return profile


def calculate_profile_status(profile):
    fields = {
        "full_name": profile.full_name,
        "headline": profile.headline,
        "location": profile.location,
        "summary": profile.summary,
        "education": profile.education,
        "experience": profile.experience,
        "skills": profile.skills,
        "projects": profile.projects,
        "interests": profile.interests,
        "target_roles": profile.target_roles,
        "preferred_locations": profile.preferred_locations,
        "preferred_industries": profile.preferred_industries,
    }

    completed = [
        field
        for field, value in fields.items()
        if value
    ]

    missing = [
        field
        for field, value in fields.items()
        if not value
    ]

    percentage = round(
        len(completed) / len(fields) * 100
    )

    return {
        "completion_percentage": percentage,
        "completed_fields": completed,
        "missing_fields": missing,
        "has_resume": bool(
            profile.resume_path or profile.resume_text
        ),
        "ready_for_matching": bool(
            profile.skills
            or profile.experience
            or profile.interests
        ),
    }