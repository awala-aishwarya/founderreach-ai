import re
from io import BytesIO
from zipfile import ZipFile

import pymupdf
from docx import Document


MAX_PAGES = 30
MAX_TEXT_LENGTH = 100_000
MAX_DOCX_UNCOMPRESSED_SIZE = 30 * 1024 * 1024


class ResumeParsingError(ValueError):
    pass


def clean_text(text: str) -> str:
    text = text.replace("\x00", "")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf(content: bytes) -> str:
    with pymupdf.open(
        stream=content,
        filetype="pdf",
    ) as document:

        if document.needs_pass:
            raise ResumeParsingError(
                "Password-protected PDFs are not supported."
            )

        if document.page_count > MAX_PAGES:
            raise ResumeParsingError(
                f"Resume must not exceed {MAX_PAGES} pages."
            )

        pages = []

        for page in document:
            pages.append(page.get_text("text", sort=True))

        return "\n".join(pages)


def extract_docx(content: bytes) -> str:
    with ZipFile(BytesIO(content)) as archive:
        total_size = sum(
            item.file_size
            for item in archive.infolist()
        )

        if total_size > MAX_DOCX_UNCOMPRESSED_SIZE:
            raise ResumeParsingError(
                "DOCX document exceeds processing limits."
            )

        if "word/document.xml" not in archive.namelist():
            raise ResumeParsingError(
                "Invalid DOCX document."
            )

    document = Document(BytesIO(content))

    parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            parts.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            cells = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if cells:
                parts.append(" | ".join(cells))

    return "\n".join(parts)


def extract_txt(content: bytes) -> str:
    return content.decode("utf-8-sig")


def parse_resume(
    content: bytes,
    extension: str,
) -> str:

    try:
        if extension == ".pdf":
            text = extract_pdf(content)

        elif extension == ".docx":
            text = extract_docx(content)

        elif extension == ".txt":
            text = extract_txt(content)

        else:
            raise ResumeParsingError(
                "Unsupported resume format."
            )

    except ResumeParsingError:
        raise

    except Exception as exc:
        raise ResumeParsingError(
            "Unable to read the resume. "
            "Please upload a valid document."
        ) from exc

    text = clean_text(text)

    if len(text) < 20:
        raise ResumeParsingError(
            "Insufficient readable text. "
            "Please upload a text-based resume "
            "or complete your profile manually."
        )

    if len(text) > MAX_TEXT_LENGTH:
        raise ResumeParsingError(
            "Resume exceeds the text processing limit."
        )

    return text