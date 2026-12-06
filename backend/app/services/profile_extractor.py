import json
import re

from functools import lru_cache
from pathlib import Path

import spacy


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@lru_cache(maxsize=1)
def get_nlp():
    return spacy.load("en_core_web_sm")


@lru_cache(maxsize=1)
def load_skills():
    with open(
        DATA_DIR / "skills_taxonomy.json",
        encoding="utf-8-sig",
    ) as file:
        return json.load(file)


SECTION_ALIASES = {
    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "qualifications",
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "internships",
        "employment",
        "internship experience",
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "technical projects",
    ],
    "skills": [
        "skills",
        "technical skills",
        "core skills",
        "technical expertise",
        "technologies",
    ],
    "interests": [
        "interests",
        "areas of interest",
        "research interests",
    ],
    "summary": [
        "summary",
        "professional summary",
        "objective",
        "career objective",
        "profile",
        "about me",
    ],
    "other": [
        "certifications",
        "achievements",
        "awards",
        "publications",
        "languages",
        "references",
        "contact",
    ],
}


def unique_values(values):
    result = []
    seen = set()

    for value in values:
        value = value.strip()
        key = value.casefold()

        if value and key not in seen:
            seen.add(key)
            result.append(value)

    return result


def split_sections(text: str) -> dict:
    sections = {"header": []}
    current = "header"

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        normalized = line.lower().strip(": ")
        matched = None

        for section, aliases in SECTION_ALIASES.items():
            if normalized in aliases:
                matched = section
                break

        if matched:
            current = matched
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)

    return sections


def extract_skills(text: str) -> list[str]:
    taxonomy = load_skills()
    detected = []

    for category, skills in taxonomy.items():
        for skill in skills:
            pattern = (
                r"(?<![\w+#])"
                + re.escape(skill)
                + r"(?![\w+#])"
            )

            flags = (
                0 if skill in {"C", "R", "Go"}
                else re.IGNORECASE
            )

            if re.search(pattern, text, flags):
                detected.append(skill)

    return unique_values(detected)


def extract_links(text: str) -> dict:
    links = {
        "github_url": "",
        "linkedin_url": "",
        "portfolio_url": "",
    }

    pattern = (
        r"(?:https?://|www\.)[^\s<>()]+"
        r"|(?:github\.com|linkedin\.com)/[^\s<>()]+"
    )

    for match in re.findall(
        pattern,
        text,
        flags=re.IGNORECASE,
    ):
        url = match.rstrip(".,;:]}")

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        lower = url.lower()

        if "github.com/" in lower:
            links["github_url"] = url

        elif "linkedin.com/" in lower:
            links["linkedin_url"] = url

        elif not links["portfolio_url"]:
            links["portfolio_url"] = url

    return links


def extract_name(header: list[str]) -> str:
    nlp = get_nlp()

    for line in header[:5]:
        if len(line) > 80:
            continue

        if "@" in line or "http" in line.lower():
            continue

        document = nlp(line)

        for entity in document.ents:
            if entity.label_ == "PERSON":
                return entity.text.strip()

    return ""


def extract_location(header: list[str]) -> str:
    nlp = get_nlp()

    indian_cities = [
        "Hyderabad",
        "Bengaluru",
        "Bangalore",
        "Mumbai",
        "Delhi",
        "New Delhi",
        "Pune",
        "Chennai",
        "Kolkata",
        "Ahmedabad",
        "Gurugram",
        "Gurgaon",
        "Noida",
        "Jaipur",
        "Kochi",
        "Indore",
        "Chandigarh",
        "Coimbatore",
        "Visakhapatnam",
        "Vijayawada",
        "Bhubaneswar",
        "Lucknow",
        "Surat",
        "Nagpur",
    ]

    locations = []

    for line in header[:8]:
        if "@" in line or "http" in line.lower():
            continue

        for city in indian_cities:
            if re.search(
                r"\b" + re.escape(city) + r"\b",
                line,
                re.IGNORECASE,
            ):
                locations.append(city)

        document = nlp(line)

        locations.extend(
            entity.text
            for entity in document.ents
            if entity.label_ == "GPE"
        )

    return ", ".join(unique_values(locations))


def extract_profile(text: str) -> dict:
    sections = split_sections(text)

    header = sections.get("header", [])

    emails = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text,
    )

    profile = {
        "full_name": extract_name(header),
        "headline": "",
        "location": extract_location(header),
        "summary": " ".join(
            sections.get("summary", [])
        ),
        "education": [
            {"description": line}
            for line in sections.get("education", [])
        ],
        "experience": [
            {"description": line}
            for line in sections.get("experience", [])
        ],
        "projects": [
            {"description": line}
            for line in sections.get("projects", [])
        ],
        "skills": extract_skills(
    "\n".join(
        sections.get("skills", [])
        + sections.get("experience", [])
        + sections.get("projects", [])
    )
    if sections.get("skills")
    else re.sub(
        r"(?:https?://|www\.)\S+",
        "",
        "\n".join(
            line
            for section, lines in sections.items()
            if section != "interests"
            for line in lines
        ),
    )
),
        "interests": unique_values(
            sections.get("interests", [])
        ),
        "target_roles": [],
        "preferred_locations": [],
        "preferred_industries": [],
        "work_mode": "flexible",
        "detected_email": emails[0] if emails else "",
    }

    profile.update(extract_links(text))

    return profile