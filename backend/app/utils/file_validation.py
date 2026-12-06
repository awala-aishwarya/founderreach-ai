from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.core.config import settings


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
}


async def validate_resume_file(
    file: UploadFile,
) -> tuple[str, bytes]:

    filename = file.filename or ""

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only PDF, DOCX and TXT files are supported.",
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    content = await file.read(max_size + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=(
                f"Resume must not exceed "
                f"{settings.MAX_UPLOAD_SIZE_MB} MB."
            ),
        )

    if extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file.",
            )

    elif extension == ".docx":
        if not content.startswith(b"PK\x03\x04"):
            raise HTTPException(
                status_code=400,
                detail="Invalid DOCX file.",
            )

    elif extension == ".txt":
        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="TXT files must use UTF-8 encoding.",
            )

        if b"\x00" in content:
            raise HTTPException(
                status_code=400,
                detail="Invalid text file.",
            )

    return extension, content