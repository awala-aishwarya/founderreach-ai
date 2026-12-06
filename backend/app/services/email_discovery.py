import json
import re

from pathlib import Path
from urllib.parse import urlparse
from datetime import datetime, timezone

from app.services.email_verification import (
    validate_email_syntax,
    is_generic_email,
    verify_professional_email,
)


DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
)

EVIDENCE_FILE = DATA_DIR / "email_evidence.json"


EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9-]+"
    r"(?:\.[A-Za-z0-9-]+)+"
)


def normalize_name(value: str) -> str:
    return " ".join(
        value.casefold().split()
    )


def valid_source_url(url: str) -> bool:
    parsed = urlparse(url)

    return (
        parsed.scheme in {"http", "https"}
        and bool(parsed.hostname)
        and not parsed.username
        and not parsed.password
    )


def extract_public_emails(
    text: str,
) -> list[dict]:

    results = []
    seen = set()

    for match in EMAIL_PATTERN.finditer(text):

        address = match.group().rstrip(".")

        validation = validate_email_syntax(
            address
        )

        if not validation["valid"]:
            continue

        email = validation["normalized_email"]

        if email.casefold() in seen:
            continue

        seen.add(email.casefold())

        results.append({
            "email": email,
            "domain": validation["domain"],
            "generic_address": is_generic_email(
                email
            ),
            "founder_attributed": False,
            "requires_review": True,
        })

    return results


def load_email_evidence(
    path: Path = EVIDENCE_FILE,
) -> list[dict]:

    if not path.exists():
        return []

    with path.open(
        "r",
        encoding="utf-8-sig",
    ) as file:

        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(
            "Email evidence must be a JSON list."
        )

    if not all(
        isinstance(record, dict)
        for record in records
    ):
        raise ValueError(
            "Every evidence record must be an object."
        )

    return records


def validate_evidence_record(
    record: dict,
) -> list[str]:

    errors = []

    required_fields = [
        "startup_name",
        "email",
        "source_url",
        "source_excerpt",
        "contact_type",
        "reviewed_at",
    ]

    for field in required_fields:

        value = record.get(field)

        if (
            not isinstance(value, str)
            or not value.strip()
        ):
            errors.append(
                f"Missing or invalid field: {field}"
            )

    email = record.get("email", "")

    if not isinstance(email, str):
        return errors + ["Invalid email value."]

    syntax = validate_email_syntax(email)

    if not syntax["valid"]:
        errors.append("Invalid email syntax.")

    source_url = record.get("source_url", "")

    if (
        not isinstance(source_url, str)
        or not valid_source_url(source_url)
    ):
        errors.append("Invalid source URL.")

    excerpt = record.get("source_excerpt", "")

    if not isinstance(excerpt, str):
        excerpt = ""

    if email.casefold() not in excerpt.casefold():
        errors.append(
            "Source excerpt must contain the email."
        )

    contact_type = record.get("contact_type")

    if contact_type not in {
        "founder",
        "company",
    }:
        errors.append(
            "Invalid contact type."
        )

    if record.get("reviewed") is not True:
        errors.append(
            "Evidence requires manual review."
        )

    reviewed_at = record.get("reviewed_at", "")

    try:
        datetime.fromisoformat(
            reviewed_at.replace("Z", "+00:00")
        )
    except (ValueError, TypeError, AttributeError):
        errors.append(
            "Invalid review timestamp."
        )

    if contact_type == "founder":

        founder_name = record.get(
            "founder_name",
            "",
        )

        if (
            not isinstance(founder_name, str)
            or not founder_name.strip()
        ):
            errors.append(
                "Founder name is required."
            )

        elif normalize_name(
            founder_name
        ) not in normalize_name(excerpt):

            errors.append(
                "Source excerpt must identify "
                "the founder."
            )

        if is_generic_email(email):
            errors.append(
                "Generic company addresses cannot "
                "be attributed to individual founders."
            )

    return errors


def find_founder_evidence(
    founder_name: str,
    startup_name: str,
    records: list[dict],
) -> list[dict]:

    matches = []

    for record in records:

        if validate_evidence_record(record):
            continue

        if record["contact_type"] != "founder":
            continue

        if normalize_name(
            record["founder_name"]
        ) != normalize_name(founder_name):
            continue

        if normalize_name(
            record["startup_name"]
        ) != normalize_name(startup_name):
            continue

        matches.append(record)

    return matches


def discover_founder_email(
    founder_name: str,
    startup_name: str,
    company_domain: str,
    records: list[dict],
    perform_dns: bool = True,
) -> dict:

    evidence = find_founder_evidence(
        founder_name,
        startup_name,
        records,
    )

    if not evidence:

        result = verify_professional_email(
            email=None,
            company_domain=company_domain,
            perform_dns=False,
        )

        result["evidence_count"] = 0
        result["source_excerpt"] = ""

        return result

    verified_results = []

    for record in evidence:

        result = verify_professional_email(
            email=record["email"],
            company_domain=company_domain,
            source_url=record["source_url"],
            explicitly_published=True,
            founder_attributed=True,
            perform_dns=perform_dns,
        )

        result["source_excerpt"] = (
            record["source_excerpt"]
        )

        result["evidence_count"] = len(
            evidence
        )

        verified_results.append(result)

    verified_results.sort(
        key=lambda item: (
            -item["confidence"],
            item["email"],
        )
    )

    return verified_results[0]


def get_company_contacts(
    startup_name: str,
    records: list[dict],
) -> list[dict]:

    contacts = []

    for record in records:

        if validate_evidence_record(record):
            continue

        if record["contact_type"] != "company":
            continue

        if normalize_name(
            record["startup_name"]
        ) != normalize_name(startup_name):
            continue

        contacts.append({
            "email": record["email"],
            "source_url": record["source_url"],
            "contact_type": "company",
            "reviewed_at": record["reviewed_at"],
        })

    return contacts