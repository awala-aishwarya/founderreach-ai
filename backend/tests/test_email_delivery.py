import pytest

from app.core.config import settings

from app.services.email_delivery import (
    deliver_test_email,
    EmailDeliveryError,
    get_delivery_configuration,
)


def test_simulated_delivery(monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", True
    )

    result = deliver_test_email(
        "Test subject",
        "Test body",
        "Example Founder",
        "Example Startup",
        simulate=True,
    )

    assert result["success"] is True
    assert result["actual_email_sent"] is False
    assert result["mode"] == "simulation"


def test_disabled_test_mode(monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", False
    )

    with pytest.raises(EmailDeliveryError):

        deliver_test_email(
            "Test",
            "Test body",
            "Founder",
            "Startup",
            simulate=True,
        )


def test_missing_smtp_configuration(monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", True
    )

    monkeypatch.setattr(
        settings, "SMTP_USERNAME", ""
    )

    monkeypatch.setattr(
        settings, "SMTP_PASSWORD", ""
    )

    monkeypatch.setattr(
        settings, "TEST_RECIPIENT", ""
    )

    with pytest.raises(EmailDeliveryError):

        deliver_test_email(
            "Test",
            "Test body",
            "Founder",
            "Startup",
        )


def test_external_recipient_blocked(monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", True
    )

    monkeypatch.setattr(
        settings,
        "SMTP_USERNAME",
        "sender@example.com",
    )

    monkeypatch.setattr(
        settings,
        "SMTP_PASSWORD",
        "fake-test-password",
    )

    monkeypatch.setattr(
        settings,
        "TEST_RECIPIENT",
        "other@example.com",
    )

    with pytest.raises(
        EmailDeliveryError,
        match="must match",
    ):

        deliver_test_email(
            "Test",
            "Test body",
            "Founder",
            "Startup",
        )


def test_invalid_subject_blocked(monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", True
    )

    with pytest.raises(EmailDeliveryError):

        deliver_test_email(
            "Hello\nBcc: other@example.com",
            "Test body",
            "Founder",
            "Startup",
            simulate=True,
        )


def test_founder_delivery_disabled():

    result = get_delivery_configuration()

    assert result["founder_delivery_enabled"] is False