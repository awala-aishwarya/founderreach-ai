import json

from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, StrictUndefined

from app.services.personalization_service import (
    build_personalization,
)


TEMPLATE_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "email_templates.json"
)

SUPPORTED_TONES = {
    "professional",
    "friendly",
    "concise",
}

SUPPORTED_DRAFT_TYPES = {
    "outreach",
    "follow_up",
    "thank_you",
}


@lru_cache(maxsize=1)
def load_templates():

    with TEMPLATE_FILE.open(
        encoding="utf-8-sig"
    ) as file:
        return json.load(file)


environment = Environment(
    undefined=StrictUndefined,
    autoescape=False,
)


def render_template(template, context):

    return environment.from_string(
        template
    ).render(**context)


def shorten(text, limit=220):

    text = " ".join(str(text or "").split())

    if len(text) <= limit:
        return text

    return (
        text[:limit]
        .rsplit(" ", 1)[0]
        .rstrip(".,;")
        + "..."
    )


def build_intro(context):

    name = context["candidate_name"]

    headline = context["candidate_headline"]

    if headline:
        return (
            f"I'm {name}, and my professional "
            f"focus is {headline}."
        )

    return (
        f"I'm {name}, and I'm exploring "
        "opportunities to contribute to "
        "technology teams."
    )


def build_company_interest(context):

    startup = context["startup_name"]

    interests = context["aligned_interests"]

    shared_skills = context["shared_skills"]

    if interests:

        interest_text = ", ".join(interests)

        return (
            f"I'm interested in {startup} because "
            f"its work aligns with my interests "
            f"in {interest_text}."
        )

    if shared_skills:

        skills_text = ", ".join(shared_skills)

        return (
            f"I'm interested in exploring "
            f"opportunities at {startup}, "
            f"particularly where my skills in "
            f"{skills_text} could be relevant."
        )

    industry = context["startup_industry"]

    if industry:

        return (
            f"I came across {startup} while "
            f"exploring companies working in "
            f"{industry}."
        )

    return (
        f"I came across {startup} and would "
        "like to learn more about your team."
    )


def build_candidate_value(context, tone):

    skills = context["candidate_skills"]

    project = context["project"]

    experience = context["experience"]

    parts = []

    if skills:
        parts.append(
            "My technical skills include "
            + ", ".join(skills)
            + "."
        )

    if project and tone != "concise":
        parts.append(
            "One project from my background is: "
            + shorten(project).rstrip(".")
            + "."
        )

    elif experience and tone != "concise":
        parts.append(
            "My experience includes: "
            + shorten(experience).rstrip(".")
            + "."
        )

    return " ".join(parts)


def build_role_interest(context):

    roles = context["target_roles"]

    if not roles:
        return ""

    return (
        "I'm particularly interested in "
        + " or ".join(roles)
        + " opportunities."
    )


def build_signature(context, closing):

    lines = [
        closing,
        context["candidate_name"],
    ]

    if context["github_url"]:
        lines.append(
            f"GitHub: {context['github_url']}"
        )

    if context["portfolio_url"]:
        lines.append(
            f"Portfolio: {context['portfolio_url']}"
        )

    return "\n".join(lines)


def generate_personalized_email(
    profile,
    founder,
    startup,
    tone="professional",
    draft_type="outreach",
):

    if tone not in SUPPORTED_TONES:
        raise ValueError("Unsupported email tone.")

    if draft_type not in SUPPORTED_DRAFT_TYPES:
        raise ValueError("Unsupported draft type.")

    context = build_personalization(
        profile,
        founder,
        startup,
    )

    template = load_templates()[draft_type][tone]

    subject = render_template(
        template["subject"],
        context,
    )

    greeting = render_template(
        template["greeting"],
        context,
    )

    paragraphs = [greeting]

    if draft_type == "outreach":

        paragraphs.append(
            build_intro(context)
        )

        paragraphs.append(
            build_company_interest(context)
        )

        candidate_value = build_candidate_value(
            context,
            tone,
        )

        if candidate_value:
            paragraphs.append(candidate_value)

        role_interest = build_role_interest(
            context
        )

        if role_interest:
            paragraphs.append(role_interest)

    elif draft_type == "follow_up":

        paragraphs.append(
            "I wanted to follow up on my interest "
            f"in opportunities at {startup.name}."
        )

        paragraphs.append(
            build_company_interest(context)
        )

    elif draft_type == "thank_you":

        paragraphs.append(
            "Thank you for taking the time to "
            "connect with me. I appreciate the "
            "opportunity to learn more about "
            f"{startup.name}."
        )

    paragraphs.append(template["cta"])

    paragraphs.append(
        build_signature(
            context,
            template["closing"],
        )
    )

    body = "\n\n".join(
        paragraph
        for paragraph in paragraphs
        if paragraph
    )

    return {
        "subject": subject,
        "body": body,
        "tone": tone,
        "draft_type": draft_type,
        "personalization_evidence": context["evidence"],
        "generation_method": (
            "Evidence-grounded template generation"
        ),
        "paid_api_required": False,
    }