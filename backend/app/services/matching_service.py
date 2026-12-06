import json
import re

import numpy as np

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.founder import Founder
from app.models.startup import Startup

from app.services.embedding_service import (
    encode_texts,
)

from app.services.match_explainer import (
    generate_match_reasons,
)


MATCH_WEIGHTS = {
    "semantic": 0.40,
    "skills": 0.25,
    "industry_interests": 0.15,
    "background": 0.10,
    "location": 0.10,
}


def normalize(value: str) -> str:
    return " ".join(
        str(value).casefold().split()
    )


def flatten_entries(entries) -> list[str]:
    result = []

    for entry in entries or []:
        if isinstance(entry, dict):
            result.append(
                " ".join(
                    str(value)
                    for value in entry.values()
                    if value
                )
            )

        elif entry:
            result.append(str(entry))

    return result


def contains_phrase(
    phrase: str,
    text: str,
) -> bool:

    phrase = normalize(phrase)

    if not phrase:
        return False

    pattern = (
        r"(?<![\w+#])"
        + re.escape(phrase)
        + r"(?![\w+#])"
    )

    return bool(
        re.search(pattern, normalize(text))
    )


def find_overlaps(
    values: list[str],
    target_text: str,
) -> list[str]:

    result = []
    seen = set()

    for value in values or []:
        key = normalize(value)

        if key not in seen and contains_phrase(
            value,
            target_text,
        ):
            seen.add(key)
            result.append(value)

    return result


def build_candidate_text(profile) -> str:
    parts = [
        profile.headline,
        "Skills: " + ", ".join(profile.skills or []),
        "Interests: " + ", ".join(profile.interests or []),
        "Target roles: " + ", ".join(
            profile.target_roles or []
        ),
        profile.summary,
        " ".join(
            flatten_entries(profile.experience)
        ),
        " ".join(
            flatten_entries(profile.projects)
        ),
        " ".join(
            flatten_entries(profile.education)
        ),
        "Preferred industries: " + ", ".join(
            profile.preferred_industries or []
        ),
    ]

    return "\n".join(
        part for part in parts if part
    )


def build_founder_text(
    founder,
    startup,
) -> str:

    parts = [
        founder.role,
        founder.bio,
        startup.description,
        startup.industry,
        " ".join(startup.technologies or []),
        " ".join(startup.tags or []),
        " ".join(founder.skills or []),
        " ".join(founder.interests or []),
        " ".join(
            flatten_entries(founder.education)
        ),
        " ".join(
            flatten_entries(founder.experience)
        ),
    ]

    return "\n".join(
        part for part in parts if part
    )


def calculate_match(
    profile,
    founder,
    startup,
    semantic_score: float,
) -> dict:

    semantic_score = float(
        np.clip(semantic_score, 0.0, 1.0)
    )

    technology_text = " ".join(
        (startup.technologies or [])
        + (founder.skills or [])
    )

    company_text = " ".join([
        startup.description or "",
        startup.industry or "",
        technology_text,
        " ".join(startup.tags or []),
        " ".join(founder.interests or []),
    ])

    shared_skills = find_overlaps(
        profile.skills or [],
        technology_text,
    )

    aligned_interests = find_overlaps(
        profile.interests or [],
        company_text,
    )

    candidate_skills = {
        normalize(skill)
        for skill in profile.skills or []
        if normalize(skill)
    }

    skill_score = (
        len(shared_skills)
        / len(candidate_skills)
        if candidate_skills
        else 0.0
    )

    industry_match = (
        normalize(startup.industry)
        in {
            normalize(industry)
            for industry in (
                profile.preferred_industries or []
            )
        }
    )

    interest_count = len({
        normalize(interest)
        for interest in profile.interests or []
        if normalize(interest)
    })

    interest_score = (
        len(aligned_interests) / interest_count
        if interest_count
        else 0.0
    )

    industry_components = []

    if profile.preferred_industries:
        industry_components.append(
            float(industry_match)
        )

    if profile.interests:
        industry_components.append(
            interest_score
        )

    industry_interest_score = (
        sum(industry_components)
        / len(industry_components)
        if industry_components
        else 0.0
    )

    candidate_background = (
        flatten_entries(profile.education)
        + flatten_entries(profile.experience)
    )

    founder_background = (
        flatten_entries(founder.education)
        + flatten_entries(founder.experience)
    )

    founder_background_text = " ".join(
        founder_background
    )

    background_matches = find_overlaps(
        [
            entry
            for entry in candidate_background
            if len(entry.strip()) >= 8
        ],
        founder_background_text,
    )

    background_score = (
        len(background_matches)
        / len(candidate_background)
        if candidate_background
        else 0.0
    )

    preferred_locations = {
        normalize(location)
        for location in (
            profile.preferred_locations or []
        )
        if normalize(location) != "remote"
    }

    location_match = (
        normalize(startup.city)
        in preferred_locations
    )

    location_score = float(location_match)

    components = {
        "semantic": semantic_score,
        "skills": skill_score,
        "industry_interests": industry_interest_score,
        "background": background_score,
        "location": location_score,
    }

    available = {
        "semantic": True,
        "skills": bool(
            candidate_skills and technology_text.strip()
        ),
        "industry_interests": bool(
            industry_components and company_text.strip()
        ),
        "background": bool(
            candidate_background and founder_background
        ),
        "location": bool(
            preferred_locations and startup.city
        ),
    }

    active_weight = sum(
        MATCH_WEIGHTS[key]
        for key in components
        if available[key]
    )

    weighted_score = sum(
        components[key] * MATCH_WEIGHTS[key]
        for key in components
        if available[key]
    )

    final_score = (
        weighted_score / active_weight
        if active_weight
        else 0.0
    )

    match_score = round(
        float(np.clip(final_score, 0, 1)) * 100,
        2,
    )

    reasons = generate_match_reasons(
        shared_skills=shared_skills,
        aligned_interests=aligned_interests,
        industry_match=industry_match,
        location_match=location_match,
        background_matches=background_matches,
        semantic_score=semantic_score,
        startup_name=startup.name,
        startup_industry=startup.industry,
        startup_city=startup.city,
    )

    return {
        "founder_id": founder.id,
        "founder_name": founder.full_name,
        "founder_role": founder.role,
        "startup_id": startup.id,
        "startup_name": startup.name,
        "industry": startup.industry,
        "city": startup.city,
        "match_score": match_score,
        "score_breakdown": {
            key: round(value * 100, 2)
            if available[key]
            else None
            for key, value in components.items()
        },
        "evidence_coverage": round(
            active_weight * 100,
            2,
        ),
        "shared_skills": shared_skills,
        "aligned_interests": aligned_interests,
        "background_matches": background_matches,
        "industry_match": industry_match,
        "location_match": location_match,
        "match_reasons": reasons,
        "email_status": founder.email_status,
        "email_confidence": founder.email_confidence,
        "source_urls": list(dict.fromkeys(
            (founder.source_urls or [])
            + (startup.source_urls or [])
        )),
    }


def rank_founders(
    db: Session,
    profile,
    limit: int = 20,
) -> list[dict]:

    records = db.execute(
        select(Founder, Startup)
        .join(
            Startup,
            Founder.startup_id == Startup.id,
        )
    ).all()

    if not records:
        return []

    candidate_text = build_candidate_text(
        profile
    )

    founder_texts = [
        build_founder_text(founder, startup)
        for founder, startup in records
    ]

    embeddings = encode_texts(
        [candidate_text] + founder_texts
    )

    candidate_embedding = embeddings[0]

    similarities = (
        embeddings[1:] @ candidate_embedding
    )

    matches = []

    for index, (founder, startup) in enumerate(
        records
    ):
        match = calculate_match(
            profile=profile,
            founder=founder,
            startup=startup,
            semantic_score=float(
                similarities[index]
            ),
        )

        matches.append(match)

    matches.sort(
        key=lambda item: (
            -item["match_score"],
            -item["evidence_coverage"],
            item["founder_id"],
        )
    )

    results = matches[:limit]

    for rank, match in enumerate(
        results,
        start=1,
    ):
        match["rank"] = rank

    return results