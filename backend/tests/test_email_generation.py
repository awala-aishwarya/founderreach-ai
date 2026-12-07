from types import SimpleNamespace

import pytest

from app.services.email_generation import (
    generate_personalized_email,
    load_templates,
)

from app.services.email_quality import (
    evaluate_email_quality,
)


@pytest.fixture
def sample_context():

    profile = SimpleNamespace(
        full_name="John Smith",
        headline="AI Engineer",
        skills=["Python", "Machine Learning"],
        interests=["AI Agents"],
        education=[],
        experience=[],
        projects=[
            {"description": "AI appointment scheduling system"}
        ],
        preferred_industries=["Artificial Intelligence"],
        preferred_locations=["Bengaluru"],
        target_roles=["AI Engineer"],
        github_url="",
        portfolio_url="",
    )

    founder = SimpleNamespace(
        full_name="Example Founder",
        role="Co-founder",
        education=[],
        experience=[],
        source_urls=["https://example.com/team"],
    )

    startup = SimpleNamespace(
        name="Example AI",
        description="Building AI Agents using Python",
        industry="Artificial Intelligence",
        technologies=["Python", "AI Agents"],
        tags=["AI Agents"],
        city="Bengaluru",
        source_urls=["https://example.com"],
    )

    return profile, founder, startup


def test_templates_available():

    templates = load_templates()

    assert len(templates) == 3
    assert len(templates["outreach"]) == 3


@pytest.mark.parametrize(
    "tone",
    ["professional", "friendly", "concise"],
)
def test_email_generation(sample_context, tone):

    result = generate_personalized_email(
        *sample_context,
        tone=tone,
    )

    assert result["subject"]
    assert result["body"]
    assert result["tone"] == tone
    assert "Example AI" in result["body"]
    assert "John Smith" in result["body"]
    assert result["paid_api_required"] is False


def test_personalization_evidence(sample_context):

    result = generate_personalized_email(
        *sample_context
    )

    evidence = result["personalization_evidence"]

    assert evidence
    assert any(
        item["type"] == "interests"
        for item in evidence
    )


def test_invalid_tone(sample_context):

    with pytest.raises(ValueError):

        generate_personalized_email(
            *sample_context,
            tone="invalid",
        )


def test_invalid_draft_type(sample_context):

    with pytest.raises(ValueError):

        generate_personalized_email(
            *sample_context,
            draft_type="invalid",
        )


def test_quality_generated_email(sample_context):

    result = generate_personalized_email(
        *sample_context
    )

    quality = evaluate_email_quality(
        result["subject"],
        result["body"],
        "Example Founder",
        "Example AI",
        result["personalization_evidence"],
    )

    assert quality["ready_for_review"] is True
    assert quality["manual_review_required"] is True


def test_quality_empty_email():

    result = evaluate_email_quality("", "")

    assert result["ready_for_review"] is False


def test_quality_unresolved_placeholder():

    result = evaluate_email_quality(
        "Hello {{ founder_name }}",
        "Example message.",
    )

    assert result["ready_for_review"] is False


def test_quality_header_injection():

    result = evaluate_email_quality(
        "Hello\nBcc: example@example.com",
        "Example message.",
    )

    assert result["checks"]["safe_subject"] is False
    assert result["ready_for_review"] is False