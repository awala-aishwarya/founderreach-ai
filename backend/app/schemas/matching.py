from pydantic import BaseModel, Field


class MatchScoreBreakdown(BaseModel):
    semantic: float | None = None
    skills: float | None = None
    industry_interests: float | None = None
    background: float | None = None
    location: float | None = None


class FounderMatchResponse(BaseModel):
    rank: int

    founder_id: int
    founder_name: str
    founder_role: str

    startup_id: int
    startup_name: str

    industry: str
    city: str

    match_score: float = Field(
        ge=0,
        le=100,
    )

    score_breakdown: MatchScoreBreakdown

    evidence_coverage: float = Field(
        ge=0,
        le=100,
    )

    shared_skills: list[str]
    aligned_interests: list[str]
    background_matches: list[str]

    industry_match: bool
    location_match: bool

    match_reasons: list[str]

    email_status: str
    email_confidence: float

    source_urls: list[str]


class MatchingResponse(BaseModel):
    candidate_name: str
    total_matches: int

    algorithm: str
    model: str

    matches: list[FounderMatchResponse]