from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

from app.api.dependencies import get_current_user
from app.models.user import User

from app.repositories.profile_repository import (
    get_or_create_profile,
    calculate_profile_status,
)

from app.services.matching_service import (
    rank_founders,
    MATCH_WEIGHTS,
)

from app.services.embedding_service import (
    EmbeddingServiceError,
)

from app.schemas.matching import (
    MatchingResponse,
    FounderMatchResponse,
)


router = APIRouter(
    prefix="/matching",
    tags=["AI Founder Matching"],
)


def get_matching_profile(db, user_id):
    profile = get_or_create_profile(
        db,
        user_id,
    )

    status = calculate_profile_status(profile)

    if not status["ready_for_matching"]:
        raise HTTPException(
            status_code=400,
            detail=(
                "Complete your candidate profile "
                "before generating recommendations. "
                "Add skills, experience or interests."
            ),
        )

    return profile


@router.get(
    "/recommendations",
    response_model=MatchingResponse,
)
def get_recommendations(
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    min_score: float = Query(
        default=0,
        ge=0,
        le=100,
    ),
    industry: str | None = Query(default=None),
    city: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = get_matching_profile(
        db,
        current_user.id,
    )

    try:
        matches = rank_founders(
            db,
            profile,
            limit=1000000,
        )

    except EmbeddingServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    matches = [
        match
        for match in matches
        if match["match_score"] >= min_score
    ]

    if industry:
        matches = [
            match
            for match in matches
            if match["industry"].casefold()
            == industry.casefold()
        ]

    if city:
        matches = [
            match
            for match in matches
            if match["city"].casefold()
            == city.casefold()
        ]

    total_matches = len(matches)

    matches = matches[:limit]

    for rank, match in enumerate(
        matches,
        start=1,
    ):
        match["rank"] = rank

    return MatchingResponse(
        candidate_name=profile.full_name,
        total_matches=total_matches,
        algorithm="Hybrid Semantic and Rule-Based Matching",
        model=settings.EMBEDDING_MODEL,
        matches=matches,
    )


@router.get("/methodology")
def matching_methodology(
    current_user: User = Depends(get_current_user),
):
    return {
        "algorithm": (
            "Hybrid Semantic and Rule-Based Matching"
        ),
        "embedding_model": settings.EMBEDDING_MODEL,
        "device": settings.MODEL_DEVICE,
        "weights": MATCH_WEIGHTS,
        "score_range": [0, 100],
        "missing_data_policy": (
            "Unavailable scoring components are excluded "
            "and remaining weights are normalized."
        ),
        "explainability": True,
        "paid_api_required": False,
        "limitations": [
            "Scores are heuristic relevance indicators.",
            "Scores are not hiring probabilities.",
            "Recommendations depend on available source data.",
            "Missing founder background reduces evidence coverage.",
        ],
    }


@router.get(
    "/founders/{founder_id}",
    response_model=FounderMatchResponse,
)
def get_founder_match(
    founder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = get_matching_profile(
        db,
        current_user.id,
    )

    try:
        matches = rank_founders(
            db,
            profile,
            limit=1000000,
        )

    except EmbeddingServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    for match in matches:
        if match["founder_id"] == founder_id:
            return match

    raise HTTPException(
        status_code=404,
        detail="Founder not found.",
    )