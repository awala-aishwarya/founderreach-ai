from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
)
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User

from app.schemas.profile import (
    ProfileResponse,
    ProfileUpdateRequest,
    ProfileStatusResponse,
    ResumeUploadResponse,
)

from app.repositories.profile_repository import (
    get_or_create_profile,
    update_profile,
    calculate_profile_status,
)

from app.utils.file_validation import validate_resume_file

from app.services.resume_parser import (
    parse_resume,
    ResumeParsingError,
)

from app.services.profile_extractor import extract_profile


router = APIRouter(
    prefix="/profile",
    tags=["Candidate Profile"],
)


def remove_resume_file(resume_path):
    if not resume_path:
        return

    upload_root = Path(settings.UPLOAD_DIR).resolve()
    path = Path(resume_path).resolve()

    if path.is_relative_to(upload_root):
        path.unlink(missing_ok=True)


@router.get("", response_model=ProfileResponse)
def retrieve_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_or_create_profile(
        db,
        current_user.id,
    )


@router.patch("", response_model=ProfileResponse)
def edit_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_profile(
        db,
        current_user.id,
        payload.model_dump(
            exclude_unset=True,
            exclude_none=True,
        ),
    )


@router.get(
    "/status",
    response_model=ProfileStatusResponse,
)
def profile_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = get_or_create_profile(
        db,
        current_user.id,
    )

    return calculate_profile_status(profile)


@router.post(
    "/resume",
    response_model=ResumeUploadResponse,
)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.is_demo:
        raise HTTPException(
            status_code=403,
            detail=(
                "Resume uploads require a registered account. "
                "Demo users can edit their sample profile."
            ),
        )

    try:
        extension, content = await validate_resume_file(file)

        text = await run_in_threadpool(
            parse_resume,
            content,
            extension,
        )

        extracted = await run_in_threadpool(
            extract_profile,
            text,
        )

    except ResumeParsingError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()

    profile = get_or_create_profile(
        db,
        current_user.id,
    )

    old_path = profile.resume_path

    upload_directory = (
        Path(settings.UPLOAD_DIR).resolve()
        / str(current_user.id)
    )

    upload_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    filename = f"{uuid4().hex}{extension}"
    destination = upload_directory / filename

    try:
        destination.write_bytes(content)

        profile.resume_path = str(destination)
        profile.resume_text = text
        profile.updated_at = datetime.now(timezone.utc)

        db.commit()

    except Exception as exc:
        db.rollback()
        destination.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Unable to save the uploaded resume.",
        ) from exc

    warnings = []

    try:
        remove_resume_file(old_path)
    except OSError:
        warnings.append(
            "Previous resume file could not be removed."
        )

    if not extracted.get("full_name"):
        warnings.append(
            "Name could not be detected. Please enter it manually."
        )

    if not extracted.get("skills"):
        warnings.append(
            "No technical skills detected. Please review your skills."
        )

    if not extracted.get("education"):
        warnings.append(
            "Education details could not be detected."
        )

    if not extracted.get("experience"):
        warnings.append(
            "No experience section detected."
        )

    return ResumeUploadResponse(
        message=(
            "Resume processed successfully. "
            "Review and save the extracted profile."
        ),
        filename=Path(file.filename or "resume").name,
        extracted_text_length=len(text),
        extracted_profile=extracted,
        warnings=warnings,
    )


@router.delete("/resume")
def delete_resume(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = get_or_create_profile(
        db,
        current_user.id,
    )

    old_path = profile.resume_path

    try:
        remove_resume_file(old_path)
    except OSError as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to remove the resume file.",
        ) from exc

    profile.resume_path = None
    profile.resume_text = ""
    profile.updated_at = datetime.now(timezone.utc)

    db.commit()

    return {
        "message": "Resume deleted successfully.",
        "profile_retained": True,
    }