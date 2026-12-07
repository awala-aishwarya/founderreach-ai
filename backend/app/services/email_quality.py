import re


def evaluate_email_quality(
    subject,
    body,
    founder_name="",
    startup_name="",
    evidence=None,
):

    subject = str(subject or "").strip()
    body = str(body or "").strip()
    evidence = evidence or []

    word_count = len(body.split())

    combined = f"{subject}\n{body}".casefold()

    founder_first_name = (
        founder_name.split()[0].casefold()
        if founder_name.strip()
        else ""
    )

    checks = {
        "subject_present": bool(subject),
        "subject_length_valid": 0 < len(subject) <= 120,
        "body_present": bool(body),
        "body_length_valid": 25 <= word_count <= 250,
        "founder_mentioned": bool(
            founder_first_name
            and re.search(
                r"\b" + re.escape(founder_first_name) + r"\b",
                combined,
            )
        ),
        "startup_mentioned": bool(
            startup_name
            and startup_name.casefold() in combined
        ),
        "has_personalization_evidence": bool(evidence),
        "has_call_to_action": any(
            phrase in combined
            for phrase in [
                "would you",
                "connect",
                "conversation",
                "opportunity",
                "available",
                "meeting",
                "discuss",
            ]
        ),
        "no_unresolved_placeholders": not bool(
            re.search(
                r"\{\{.*?\}\}|\[(?:your name|company name|founder name|insert.*?)\]",
                combined,
                flags=re.DOTALL,
            )
        ),
        "safe_subject": (
            "\n" not in subject
            and "\r" not in subject
        ),
    }

    warnings = []

    messages = {
        "subject_present": "Add an email subject.",
        "subject_length_valid": "Keep the subject within 120 characters.",
        "body_present": "Add an email body.",
        "body_length_valid": "Aim for 25 to 250 words.",
        "founder_mentioned": "Personalize the greeting with the founder's name.",
        "startup_mentioned": "Mention the target startup.",
        "has_personalization_evidence": "Limited supporting personalization evidence.",
        "has_call_to_action": "Include a clear call to action.",
        "no_unresolved_placeholders": "Replace unresolved template placeholders.",
        "safe_subject": "Remove line breaks from the subject.",
    }

    for name, passed in checks.items():
        if not passed:
            warnings.append(messages[name])

    score = round(
        sum(checks.values()) / len(checks) * 100,
        2,
    )

    ready_for_review = all(
        checks[name]
        for name in [
            "subject_present",
            "subject_length_valid",
            "body_present",
            "no_unresolved_placeholders",
            "safe_subject",
        ]
    )

    return {
        "score": score,
        "word_count": word_count,
        "subject_length": len(subject),
        "checks": checks,
        "warnings": warnings,
        "ready_for_review": ready_for_review,
        "manual_review_required": True,
        "claim_verification": (
            "Generated evidence is provided for review. "
            "Edited claims require manual verification."
        ),
    }