def generate_match_reasons(
    shared_skills: list[str],
    aligned_interests: list[str],
    industry_match: bool,
    location_match: bool,
    background_matches: list[str],
    semantic_score: float,
    startup_name: str,
    startup_industry: str,
    startup_city: str,
) -> list[str]:

    reasons = []

    if shared_skills:
        reasons.append(
            "Your skills align with the company's "
            "technology areas: "
            + ", ".join(shared_skills[:5])
            + "."
        )

    if aligned_interests:
        reasons.append(
            "Your professional interests align with "
            "the available company information: "
            + ", ".join(aligned_interests[:4])
            + "."
        )

    if industry_match:
        reasons.append(
            f"{startup_name} operates in "
            f"{startup_industry}, one of your "
            "preferred industries."
        )

    if location_match:
        reasons.append(
            f"The startup is located in {startup_city}, "
            "one of your preferred locations."
        )

    if background_matches:
        reasons.append(
            "Available founder background information "
            "contains overlapping details: "
            + ", ".join(background_matches[:3])
            + "."
        )

    if semantic_score >= 0.40:
        reasons.append(
            "Your professional profile shows semantic "
            "alignment with the available founder "
            "and startup descriptions."
        )

    if not reasons:
        reasons.append(
            "Limited direct alignment was found in "
            "the currently available information."
        )

    return reasons