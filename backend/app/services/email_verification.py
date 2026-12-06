from datetime import datetime, timezone
from functools import lru_cache

import dns.resolver
import dns.exception

from email_validator import (
    validate_email,
    EmailNotValidError,
)


GENERIC_EMAIL_PREFIXES = {
    "info",
    "contact",
    "hello",
    "support",
    "sales",
    "careers",
    "jobs",
    "admin",
    "team",
    "office",
    "help",
    "hr",
    "marketing",
    "press",
    "media",
    "enquiries",
    "founders",
}


def validate_email_syntax(email: str) -> dict:

    try:
        result = validate_email(
            email.strip(),
            check_deliverability=False,
        )

        return {
            "valid": True,
            "normalized_email": result.normalized,
            "domain": result.domain.lower(),
            "local_part": result.local_part,
            "error": None,
        }

    except EmailNotValidError as exc:
        return {
            "valid": False,
            "normalized_email": None,
            "domain": None,
            "local_part": None,
            "error": str(exc),
        }


@lru_cache(maxsize=256)
def check_domain_mx(domain: str) -> dict:

    resolver = dns.resolver.Resolver()

    resolver.timeout = 3
    resolver.lifetime = 5

    try:
        records = resolver.resolve(
            domain,
            "MX",
        )

        mx_records = [
            {
                "priority": int(record.preference),
                "exchange": str(
                    record.exchange
                ).rstrip("."),
            }
            for record in records
        ]

        mx_records.sort(
            key=lambda record: record["priority"]
        )

        if mx_records and all(
            not record["exchange"]
            for record in mx_records
        ):
            return {
                "status": "null_mx",
                "valid": False,
                "records": [],
                "message": (
                    "Domain explicitly does not "
                    "accept email."
                ),
            }

        return {
            "status": "mx_found",
            "valid": True,
            "records": mx_records,
            "message": (
                "Domain has mail exchange records."
            ),
        }

    except dns.resolver.NXDOMAIN:
        return {
            "status": "domain_not_found",
            "valid": False,
            "records": [],
            "message": "Domain does not exist.",
        }

    except dns.resolver.NoAnswer:
        return {
            "status": "no_mx",
            "valid": None,
            "records": [],
            "message": (
                "No explicit MX records found. "
                "Mail delivery remains unconfirmed."
            ),
        }

    except dns.exception.DNSException:
        return {
            "status": "dns_unavailable",
            "valid": None,
            "records": [],
            "message": (
                "DNS lookup could not be completed."
            ),
        }


def is_generic_email(email: str) -> bool:

    local_part = (
        email.split("@", 1)[0]
        .strip()
        .casefold()
    )

    local_part = local_part.split("+", 1)[0]

    return local_part in GENERIC_EMAIL_PREFIXES


def matches_company_domain(
    email_domain: str,
    company_domain: str,
) -> bool:

    email_domain = email_domain.lower().strip(".")
    company_domain = company_domain.lower().strip(".")

    if company_domain.startswith("www."):
        company_domain = company_domain[4:]

    if not company_domain:
        return False

    return (
        email_domain == company_domain
        or email_domain.endswith(
            "." + company_domain
        )
    )


def verify_professional_email(
    email: str | None,
    company_domain: str = "",
    source_url: str = "",
    explicitly_published: bool = False,
    founder_attributed: bool = False,
    perform_dns: bool = True,
) -> dict:

    result = {
        "email": email,
        "status": "unknown",
        "confidence": 0.0,
        "syntax_valid": None,
        "domain_match": None,
        "generic_address": None,
        "mx_status": "not_checked",
        "mx_records": [],
        "source_url": source_url,
        "explicitly_published": explicitly_published,
        "founder_attributed": founder_attributed,
        "mailbox_verified": False,
        "checked_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "reasons": [],
    }

    if not email or not email.strip():

        result["reasons"].append(
            "No supported email address available."
        )

        return result

    syntax = validate_email_syntax(email)

    result["syntax_valid"] = syntax["valid"]

    if not syntax["valid"]:

        result["status"] = "invalid"

        result["reasons"].append(
            syntax["error"]
        )

        return result

    result["email"] = syntax["normalized_email"]

    result["domain_match"] = (
        matches_company_domain(
            syntax["domain"],
            company_domain,
        )
    )

    result["generic_address"] = (
        is_generic_email(result["email"])
    )

    result["status"] = "unverified"
    result["confidence"] = 0.20

    result["reasons"].append(
        "Email syntax is valid."
    )

    if result["domain_match"]:

        result["confidence"] += 0.10

        result["reasons"].append(
            "Email domain matches the company domain."
        )

    if perform_dns:

        mx = check_domain_mx(
            syntax["domain"]
        )

        result["mx_status"] = mx["status"]
        result["mx_records"] = mx["records"]

        result["reasons"].append(
            mx["message"]
        )

        if mx["valid"] is False:

            result["status"] = "invalid"
            result["confidence"] = 0.0

            return result

        if mx["valid"] is True:
            result["confidence"] += 0.15

    if result["generic_address"]:

        result["status"] = "generic_contact"

        result["reasons"].append(
            "Generic company address; not an "
            "individual founder email."
        )

    elif (
        explicitly_published
        and founder_attributed
        and source_url
    ):

        result["status"] = "published"
        result["confidence"] += 0.35

        result["reasons"].append(
            "Source evidence attributes the "
            "published address to the founder."
        )

        if result["mx_status"] == "mx_found":
            result["status"] = "domain_validated"

    else:

        result["reasons"].append(
            "Insufficient evidence to establish "
            "individual founder ownership."
        )

    result["confidence"] = round(
        min(result["confidence"], 0.85),
        2,
    )

    result["reasons"].append(
        "Individual mailbox existence and "
        "deliverability are not confirmed."
    )

    return result