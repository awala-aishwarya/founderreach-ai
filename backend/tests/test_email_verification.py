import pytest

from sqlalchemy import select

from app.main import app as fastapi_app
from app.core.database import get_db

from app.models.startup import Startup
from app.models.founder import Founder

from app.services import email_verification as verification

from app.services.email_discovery import (
    extract_public_emails,
    validate_evidence_record,
    discover_founder_email,
    get_company_contacts,
)


BASE_URL = "/api/v1/email-verification"


@pytest.fixture
def founder_evidence():

    return {
        "startup_name": "Example AI",
        "founder_name": "John Smith",
        "email": "john.smith@example.com",
        "source_url": "https://example.com/team",
        "source_excerpt": (
            "John Smith, Co-founder. "
            "Professional email: john.smith@example.com"
        ),
        "contact_type": "founder",
        "reviewed": True,
        "reviewed_at": "2026-12-06T12:00:00+00:00",
    }


@pytest.fixture
def company_evidence():

    return {
        "startup_name": "Example AI",
        "email": "hello@example.com",
        "source_url": "https://example.com/contact",
        "source_excerpt": (
            "Company contact: hello@example.com"
        ),
        "contact_type": "company",
        "reviewed": True,
        "reviewed_at": "2026-12-06T12:00:00+00:00",
    }


# EMAIL SYNTAX TESTS


def test_valid_email_syntax():

    result = verification.validate_email_syntax(
        "john.smith@example.com"
    )

    assert result["valid"] is True


def test_invalid_email_syntax():

    result = verification.validate_email_syntax(
        "invalid@@example.com"
    )

    assert result["valid"] is False


def test_missing_email():

    result = verification.verify_professional_email(
        email=None
    )

    assert result["status"] == "unknown"
    assert result["confidence"] == 0.0


def test_generic_email_detection():

    assert verification.is_generic_email(
        "hello@example.com"
    ) is True


def test_individual_email_detection():

    assert verification.is_generic_email(
        "john.smith@example.com"
    ) is False


# DOMAIN VALIDATION TESTS


def test_exact_domain_match():

    assert verification.matches_company_domain(
        "example.com",
        "example.com",
    ) is True


def test_subdomain_match():

    assert verification.matches_company_domain(
        "mail.example.com",
        "example.com",
    ) is True


def test_false_domain_match():

    assert verification.matches_company_domain(
        "fakeexample.com",
        "example.com",
    ) is False


# VERIFICATION AND CONFIDENCE TESTS


def test_unverified_individual_address():

    result = verification.verify_professional_email(
        email="john.smith@example.com",
        company_domain="example.com",
        perform_dns=False,
    )

    assert result["status"] == "unverified"
    assert result["confidence"] == 0.30
    assert result["mailbox_verified"] is False


def test_generic_contact_classification():

    result = verification.verify_professional_email(
        email="hello@example.com",
        company_domain="example.com",
        perform_dns=False,
    )

    assert result["status"] == "generic_contact"


def test_published_email_classification():

    result = verification.verify_professional_email(
        email="john.smith@example.com",
        company_domain="example.com",
        source_url="https://example.com/team",
        explicitly_published=True,
        founder_attributed=True,
        perform_dns=False,
    )

    assert result["status"] == "published"
    assert result["confidence"] == 0.65
    assert result["mailbox_verified"] is False


def test_mx_records_do_not_verify_mailbox(
    monkeypatch,
):

    monkeypatch.setattr(
        verification,
        "check_domain_mx",
        lambda domain: {
            "status": "mx_found",
            "valid": True,
            "records": [
                {
                    "priority": 10,
                    "exchange": "mail.example.com",
                }
            ],
            "message": "MX records found",
        },
    )

    result = verification.verify_professional_email(
        email="john.smith@example.com",
        company_domain="example.com",
        perform_dns=True,
    )

    assert result["mx_status"] == "mx_found"
    assert result["confidence"] == 0.45
    assert result["mailbox_verified"] is False


def test_nonexistent_domain(monkeypatch):

    monkeypatch.setattr(
        verification,
        "check_domain_mx",
        lambda domain: {
            "status": "domain_not_found",
            "valid": False,
            "records": [],
            "message": "Domain does not exist",
        },
    )

    result = verification.verify_professional_email(
        email="john.smith@example.com",
        company_domain="example.com",
        perform_dns=True,
    )

    assert result["status"] == "invalid"
    assert result["confidence"] == 0.0


# EMAIL DISCOVERY TESTS


def test_extract_unique_emails():

    text = (
        "hello@example.com "
        "john.smith@example.com "
        "hello@example.com"
    )

    results = extract_public_emails(text)

    assert len(results) == 2


def test_extracted_emails_require_review():

    results = extract_public_emails(
        "john.smith@example.com"
    )

    assert results[0]["requires_review"] is True
    assert results[0]["founder_attributed"] is False


def test_valid_founder_evidence(founder_evidence):

    assert validate_evidence_record(
        founder_evidence
    ) == []


def test_unreviewed_evidence_rejected(
    founder_evidence,
):

    founder_evidence["reviewed"] = False

    errors = validate_evidence_record(
        founder_evidence
    )

    assert errors


def test_missing_founder_attribution(
    founder_evidence,
):

    founder_evidence["source_excerpt"] = (
        "Contact: john.smith@example.com"
    )

    errors = validate_evidence_record(
        founder_evidence
    )

    assert errors


def test_generic_email_not_founder_email(
    founder_evidence,
):

    founder_evidence["email"] = "hello@example.com"

    founder_evidence["source_excerpt"] = (
        "John Smith: hello@example.com"
    )

    errors = validate_evidence_record(
        founder_evidence
    )

    assert errors


def test_source_backed_discovery(
    founder_evidence,
):

    result = discover_founder_email(
        founder_name="John Smith",
        startup_name="Example AI",
        company_domain="example.com",
        records=[founder_evidence],
        perform_dns=False,
    )

    assert result["email"] == (
        "john.smith@example.com"
    )

    assert result["status"] == "published"
    assert result["evidence_count"] == 1


def test_unknown_founder_discovery(
    founder_evidence,
):

    result = discover_founder_email(
        founder_name="Unknown Founder",
        startup_name="Example AI",
        company_domain="example.com",
        records=[founder_evidence],
        perform_dns=False,
    )

    assert result["email"] is None
    assert result["status"] == "unknown"


def test_company_contacts_separated(
    founder_evidence,
    company_evidence,
):

    contacts = get_company_contacts(
        startup_name="Example AI",
        records=[
            founder_evidence,
            company_evidence,
        ],
    )

    assert len(contacts) == 1

    assert contacts[0]["email"] == (
        "hello@example.com"
    )


# API TEST FIXTURE


@pytest.fixture
def email_client(client, monkeypatch):

    from app.api.routes import email_verification

    monkeypatch.setattr(
        email_verification,
        "load_email_evidence",
        lambda: [],
    )

    db_generator = (
        fastapi_app.dependency_overrides[get_db]()
    )

    db = next(db_generator)

    try:

        startup = Startup(
            name="Example AI",
            website="https://example.com",
            domain="example.com",
            description="Example AI startup",
            industry="Artificial Intelligence",
            city="Hyderabad",
            country="India",
        )

        db.add(startup)
        db.flush()

        founder = Founder(
            startup_id=startup.id,
            full_name="John Smith",
            role="Co-founder",
            email=None,
            email_status="unknown",
            email_confidence=0.0,
        )

        db.add(founder)
        db.flush()

        startup_id = startup.id
        founder_id = founder.id

        db.commit()

    finally:
        db_generator.close()

    response = client.post(
        "/api/v1/auth/demo"
    )

    assert response.status_code == 201

    headers = {
        "Authorization": (
            "Bearer "
            + response.json()["access_token"]
        )
    }

    return (
        client,
        headers,
        startup_id,
        founder_id,
    )


# API TESTS


def test_verification_summary(email_client):

    client, headers, _, _ = email_client

    response = client.get(
        f"{BASE_URL}/summary",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_founders"] == 1
    assert data["founders_with_email"] == 0
    assert data["email_coverage"] == 0.0


def test_founder_email_endpoint(email_client):

    client, headers, _, founder_id = email_client

    response = client.get(
        f"{BASE_URL}/founders/{founder_id}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["founder_name"] == "John Smith"
    assert data["email"] is None
    assert data["email_status"] == "unknown"
    assert data["mailbox_verified"] is False


def test_company_contacts_endpoint(email_client):

    client, headers, startup_id, _ = email_client

    response = client.get(
        f"{BASE_URL}/startups/{startup_id}/contacts",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_contacts"] == 0


def test_founder_not_found(email_client):

    client, headers, _, _ = email_client

    response = client.get(
        f"{BASE_URL}/founders/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_startup_not_found(email_client):

    client, headers, _, _ = email_client

    response = client.get(
        f"{BASE_URL}/startups/99999/contacts",
        headers=headers,
    )

    assert response.status_code == 404


def test_unauthorized_verification(client):

    response = client.get(
        f"{BASE_URL}/summary"
    )

    assert response.status_code == 401