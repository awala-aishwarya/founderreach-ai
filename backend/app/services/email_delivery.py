import smtplib
import ssl

from email.message import EmailMessage

from email_validator import (
    validate_email,
    EmailNotValidError,
)

from app.core.config import settings


class EmailDeliveryError(RuntimeError):
    pass


def normalize_address(address):

    try:
        return validate_email(
            address.strip(),
            check_deliverability=False,
        ).normalized

    except EmailNotValidError as exc:
        raise EmailDeliveryError(
            "Invalid test email configuration."
        ) from exc


def get_delivery_configuration():

    return {
        "test_mode": settings.EMAIL_TEST_MODE,
        "test_recipient_configured": bool(
            settings.TEST_RECIPIENT
        ),
        "smtp_configured": bool(
            settings.SMTP_USERNAME
            and settings.SMTP_PASSWORD
            and settings.TEST_RECIPIENT
        ),
        "founder_delivery_enabled": False,
        "demo_simulation_available": True,
    }


def deliver_test_email(
    subject,
    body,
    founder_name,
    startup_name,
    simulate=False,
):

    if not settings.EMAIL_TEST_MODE:

        raise EmailDeliveryError(
            "Delivery blocked: email test mode must be enabled."
        )

    if not subject.strip() or not body.strip():

        raise EmailDeliveryError(
            "Email content cannot be empty."
        )

    if "\n" in subject or "\r" in subject:

        raise EmailDeliveryError(
            "Invalid email subject."
        )

    if simulate:

        return {
            "success": True,
            "mode": "simulation",
            "recipient": "simulation-only",
            "event_type": "simulated_send",
            "actual_email_sent": False,
            "message": (
                "Demo delivery simulated. "
                "No actual email was sent."
            ),
        }

    if not (
        settings.TEST_RECIPIENT
        and settings.SMTP_USERNAME
        and settings.SMTP_PASSWORD
    ):

        raise EmailDeliveryError(
            "SMTP test delivery is not configured."
        )

    recipient = normalize_address(
        settings.TEST_RECIPIENT
    )

    sender = normalize_address(
        settings.SMTP_USERNAME
    )

    if recipient.casefold() != sender.casefold():

        raise EmailDeliveryError(
            "For safety, the test recipient must match "
            "the configured SMTP account."
        )

    message = EmailMessage()

    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = f"[FounderReach TEST] {subject}"

    test_body = (
        "FOUNDERREACH AI - TEST DELIVERY\n"
        "This email is a test and was not sent "
        "to the intended founder.\n\n"
        f"Intended founder: {founder_name}\n"
        f"Startup: {startup_name}\n"
        "\n"
        "----------------------------------------\n\n"
        f"{body}"
    )

    message.set_content(test_body)

    try:

        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=20,
        ) as smtp:

            smtp.ehlo()

            smtp.starttls(
                context=ssl.create_default_context()
            )

            smtp.ehlo()

            smtp.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD,
            )

            refused = smtp.send_message(
                message,
                from_addr=sender,
                to_addrs=[recipient],
            )

            if refused:
                raise EmailDeliveryError(
                    "The SMTP server refused the test recipient."
                )

    except (smtplib.SMTPException, OSError) as exc:

        raise EmailDeliveryError(
            "SMTP test delivery failed. "
            "Check the email configuration."
        ) from exc

    return {
        "success": True,
        "mode": "smtp_test",
        "recipient": recipient,
        "event_type": "test_sent",
        "actual_email_sent": True,
        "message": (
            "Test email accepted by the SMTP server."
        ),
    }