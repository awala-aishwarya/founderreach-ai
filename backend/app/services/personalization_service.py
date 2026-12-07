from app.services.matching_service import (
    find_overlaps,
    flatten_entries,
)


def clean_value(value):
    return " ".join(str(value or "").split())


def build_personalization(profile, founder, startup):

    evidence = []

    company_text = " ".join(
        [
            startup.description or "",
            startup.industry or "",
            *list(startup.technologies or []),
            *list(startup.tags or []),
        ]
    )

    shared_skills = find_overlaps(
        profile.skills or [],
        company_text,
    )

    aligned_interests = find_overlaps(
        profile.interests or [],
        company_text,
    )

    founder_background = " ".join(
        flatten_entries(founder.education or [])
        + flatten_entries(founder.experience or [])
    )

    candidate_background = (
        flatten_entries(profile.education or [])
        + flatten_entries(profile.experience or [])
    )

    background_matches = find_overlaps(
        [
            item
            for item in candidate_background
            if len(item) >= 8
        ],
        founder_background,
    )

    if shared_skills:
        evidence.append({
            "type": "skills",
            "values": shared_skills[:3],
            "description": (
                "Candidate skills align with "
                "available company information."
            ),
            "source_urls": startup.source_urls or [],
        })

    if aligned_interests:
        evidence.append({
            "type": "interests",
            "values": aligned_interests[:3],
            "description": (
                "Candidate interests align with "
                "the startup's focus."
            ),
            "source_urls": startup.source_urls or [],
        })

    if background_matches:
        evidence.append({
            "type": "background",
            "values": background_matches[:2],
            "description": (
                "Available candidate and founder "
                "background information overlaps."
            ),
            "source_urls": founder.source_urls or [],
        })

    preferred_industries = [
        clean_value(item).casefold()
        for item in profile.preferred_industries or []
    ]

    industry_match = (
        clean_value(startup.industry).casefold()
        in preferred_industries
    )

    if industry_match:
        evidence.append({
            "type": "industry",
            "values": [startup.industry],
            "description": (
                "The startup operates in a "
                "preferred candidate industry."
            ),
            "source_urls": startup.source_urls or [],
        })

    preferred_locations = [
        clean_value(item).casefold()
        for item in profile.preferred_locations or []
    ]

    location_match = (
        clean_value(startup.city).casefold()
        in preferred_locations
    )

    if location_match:
        evidence.append({
            "type": "location",
            "values": [startup.city],
            "description": (
                "The startup is located in a "
                "preferred candidate location."
            ),
            "source_urls": startup.source_urls or [],
        })

    projects = flatten_entries(
        profile.projects or []
    )

    experience = flatten_entries(
        profile.experience or []
    )

    candidate_name = (
        clean_value(profile.full_name)
        or "Candidate"
    )

    founder_name = (
        clean_value(founder.full_name)
        or "there"
    )

    return {
        "candidate_name": candidate_name,
        "candidate_headline": clean_value(
            profile.headline
        ),
        "founder_name": founder_name,
        "founder_first_name": founder_name.split()[0],
        "founder_role": founder.role or "",
        "startup_name": startup.name,
        "startup_industry": startup.industry or "",
        "startup_description": startup.description or "",
        "startup_city": startup.city or "",
        "candidate_skills": (
            profile.skills or []
        )[:5],
        "target_roles": (
            profile.target_roles or []
        )[:2],
        "shared_skills": shared_skills[:3],
        "aligned_interests": aligned_interests[:3],
        "background_matches": background_matches[:2],
        "industry_match": industry_match,
        "location_match": location_match,
        "project": projects[0] if projects else "",
        "experience": experience[0] if experience else "",
        "github_url": profile.github_url or "",
        "portfolio_url": profile.portfolio_url or "",
        "evidence": evidence,
    }