from pathlib import Path
from uuid import uuid4
import secrets

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.api.dependencies import get_current_user
from app.models.user import User
from app.models.profile import CandidateProfile

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    UserUpdateRequest,
    DeleteAccountRequest,
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

DUMMY_PASSWORD_HASH = hash_password(
    secrets.token_urlsafe(32)
)


def build_token_response(user: User):
    return TokenResponse(
        access_token=create_access_token(user.id),
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    email = payload.email.lower().strip()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        )

    user = User(
        first_name=payload.first_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        consent_accepted=True,
    )

    try:
        db.add(user)
        db.flush()

        profile = CandidateProfile(
            user_id=user.id,
            full_name=user.first_name,
        )

        db.add(profile)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to create account",
        )

    return build_token_response(user)


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    email = payload.email.lower().strip()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    password_hash = (
        user.password_hash
        if user
        else DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        payload.password,
        password_hash,
    )

    if (
        user is None
        or not password_valid
        or not user.is_active
        or user.is_demo
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return build_token_response(user)


@router.post(
    "/demo",
    response_model=TokenResponse,
    status_code=201,
)
def demo_login(
    db: Session = Depends(get_db),
):
    unique_id = uuid4().hex

    user = User(
        first_name="Demo Explorer",
        email=f"demo-{unique_id}@example.com",
        password_hash=hash_password(
            secrets.token_urlsafe(32)
        ),
        consent_accepted=False,
        is_demo=True,
    )

    db.add(user)
    db.flush()

    profile = CandidateProfile(
        user_id=user.id,
        full_name="Demo Explorer",
        headline="AI/ML and Full-Stack Developer",
        location="Hyderabad, India",
        summary=(
            "Sample computer science graduate "
            "interested in building AI-powered products "
            "and scalable software applications."
        ),
        education=[
            {
                "degree": "B.Tech Computer Science",
                "institution": "Sample University",
                "graduation_year": 2026,
            }
        ],
        skills=[
            "Python",
            "FastAPI",
            "React",
            "TypeScript",
            "Machine Learning",
            "SQL",
            "LLMs",
            "RAG",
        ],
        interests=[
            "Artificial Intelligence",
            "Startups",
            "Software Engineering",
        ],
        target_roles=[
            "AI Engineer",
            "Software Engineer",
            "Python Developer",
        ],
        preferred_locations=[
            "Hyderabad",
            "Bengaluru",
            "Remote",
        ],
        preferred_industries=[
            "Artificial Intelligence",
            "SaaS",
            "Developer Tools",
        ],
    )

    db.add(profile)
    db.commit()
    db.refresh(user)

    return build_token_response(user)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.patch(
    "/me",
    response_model=UserResponse,
)
def update_me(
    payload: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.first_name is not None:
        current_user.first_name = (
            payload.first_name.strip()
        )

    if payload.theme is not None:
        current_user.theme = payload.theme

    db.commit()
    db.refresh(current_user)

    return current_user


@router.delete("/me")
def delete_account(
    payload: DeleteAccountRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.is_demo:
        if (
            not payload.password
            or not verify_password(
                payload.password,
                current_user.password_hash,
            )
        ):
            raise HTTPException(
                status_code=403,
                detail="Password confirmation failed",
            )

    profile = db.scalar(
        select(CandidateProfile).where(
            CandidateProfile.user_id == current_user.id
        )
    )

    resume_path = (
        profile.resume_path if profile else None
    )

    if resume_path:
        upload_root = settings.UPLOAD_DIR.resolve()
        file_path = Path(resume_path).resolve()

        if file_path.is_relative_to(upload_root):
            try:
                file_path.unlink(missing_ok=True)

            except OSError:
                raise HTTPException(
                    status_code=500,
                    detail="Unable to remove stored resume",
                )

    db.delete(current_user)
    db.commit()

    return {
        "message": "Account deleted successfully"
    }