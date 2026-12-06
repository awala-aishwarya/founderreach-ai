from io import BytesIO

import pymupdf
import pytest
from docx import Document

from app.services.resume_parser import (
    parse_resume,
    ResumeParsingError,
)

from app.services.profile_extractor import (
    extract_profile,
    extract_skills,
    split_sections,
)


SAMPLE_RESUME = """
John Smith
Hyderabad, India
john@example.com
https://github.com/example

SUMMARY
Software engineering graduate interested in AI.

EDUCATION
B.Tech Computer Science, Sample University, 2026

EXPERIENCE
Python Developer Intern at Sample Technologies

SKILLS
Python, FastAPI, React, SQL

PROJECTS
AI-powered appointment scheduling application

INTERESTS
Generative AI
Backend Development
"""


def test_parse_txt_resume():
    result = parse_resume(
        SAMPLE_RESUME.encode("utf-8"),
        ".txt",
    )

    assert "John Smith" in result
    assert "Python" in result


def test_parse_pdf_resume():
    document = pymupdf.open()

    page = document.new_page()

    page.insert_text(
        (50, 50),
        "John Smith\nSoftware Engineer\nPython and FastAPI",
    )

    content = document.tobytes()
    document.close()

    result = parse_resume(content, ".pdf")

    assert "John Smith" in result
    assert "FastAPI" in result


def test_parse_docx_resume():
    document = Document()

    document.add_paragraph("John Smith")
    document.add_paragraph("Software Engineer")
    document.add_paragraph("Python and FastAPI")

    buffer = BytesIO()
    document.save(buffer)

    result = parse_resume(
        buffer.getvalue(),
        ".docx",
    )

    assert "John Smith" in result
    assert "Python" in result


def test_parse_docx_table():
    document = Document()

    document.add_paragraph("John Smith")

    table = document.add_table(
        rows=1,
        cols=2,
    )

    table.cell(0, 0).text = "Technical Skills"
    table.cell(0, 1).text = "Python and SQL"

    buffer = BytesIO()
    document.save(buffer)

    result = parse_resume(
        buffer.getvalue(),
        ".docx",
    )

    assert "Technical Skills" in result
    assert "Python and SQL" in result


def test_empty_resume_rejected():
    with pytest.raises(ResumeParsingError):
        parse_resume(b"", ".txt")


def test_invalid_pdf_rejected():
    with pytest.raises(ResumeParsingError):
        parse_resume(
            b"Invalid PDF document",
            ".pdf",
        )


def test_invalid_docx_rejected():
    with pytest.raises(ResumeParsingError):
        parse_resume(
            b"Invalid DOCX document",
            ".docx",
        )


def test_unsupported_format_rejected():
    with pytest.raises(ResumeParsingError):
        parse_resume(
            b"Unsupported document",
            ".exe",
        )


def test_image_only_pdf_rejected():
    document = pymupdf.open()
    document.new_page()

    content = document.tobytes()
    document.close()

    with pytest.raises(ResumeParsingError):
        parse_resume(content, ".pdf")


def test_extract_skills():
    skills = extract_skills(
        "Python, FastAPI, React and SQL"
    )

    assert "Python" in skills
    assert "FastAPI" in skills
    assert "React" in skills
    assert "SQL" in skills


def test_skill_deduplication():
    skills = extract_skills(
        "Python, python, PYTHON"
    )

    assert skills.count("Python") == 1


def test_resume_section_detection():
    sections = split_sections(SAMPLE_RESUME)

    assert "education" in sections
    assert "experience" in sections
    assert "skills" in sections
    assert "projects" in sections
    assert "interests" in sections


def test_extract_candidate_profile():
    profile = extract_profile(SAMPLE_RESUME)

    assert profile["full_name"] == "John Smith"
    assert profile["location"] == "Hyderabad, India"

    assert "Python" in profile["skills"]
    assert len(profile["education"]) == 1
    assert len(profile["experience"]) == 1
    assert len(profile["projects"]) == 1

    assert profile["detected_email"] == "john@example.com"

    assert (
        profile["github_url"]
        == "https://github.com/example"
    )


def test_interests_not_misclassified_as_skills():
    profile = extract_profile(SAMPLE_RESUME)

    assert "Generative AI" in profile["interests"]
    assert "Generative AI" not in profile["skills"]
    assert "GitHub" not in profile["skills"]