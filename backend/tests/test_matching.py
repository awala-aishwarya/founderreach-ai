import numpy as np
import pytest

from app.main import app as fastapi_app
from app.core.database import get_db

from app.models.startup import Startup
from app.models.founder import Founder

from app.services.embedding_service import (
    cosine_similarity,
    EmbeddingServiceError,
)

from app.services.matching_service import (
    MATCH_WEIGHTS,
    find_overlaps,
)

from app.services import matching_service


BASE_URL = "/api/v1"


def fake_encode_texts(texts):
    vectors = []

    for text in texts:
        text = text.casefold()

        if "furniture" in text:
            vectors.append([0.0, 1.0, 0.0])
        else:
            vectors.append([1.0, 0.0, 0.0])

    return np.asarray(
        vectors,
        dtype=np.float32,
    )


@pytest.fixture
def matching_client(client, monkeypatch):
    monkeypatch.setattr(
        matching_service,
        "encode_texts",
        fake_encode_texts,
    )

    db_generator = (
        fastapi_app.dependency_overrides[get_db]()
    )

    db = next(db_generator)

    try:
        ai_startup = Startup(
            name="Test AI Startup",
            website="https://ai.example.com",
            domain="ai.example.com",
            description=(
                "Building AI agents using Python "
                "and machine learning."
            ),
            industry="Artificial Intelligence",
            city="Hyderabad",
            country="India",
            technologies=[
                "Python",
                "Machine Learning",
                "AI Agents",
            ],
            tags=["Generative AI"],
            source_urls=[
                "https://ai.example.com/about"
            ],
        )

        furniture_startup = Startup(
            name="Test Furniture Startup",
            website="https://furniture.example.com",
            domain="furniture.example.com",
            description=(
                "Traditional furniture manufacturing."
            ),
            industry="Manufacturing",
            city="Mumbai",
            country="India",
            technologies=["Furniture Design"],
            source_urls=[
                "https://furniture.example.com/about"
            ],
        )

        db.add_all([
            ai_startup,
            furniture_startup,
        ])

        db.flush()

        ai_founder = Founder(
            startup_id=ai_startup.id,
            full_name="Test AI Founder",
            role="Co-founder",
            bio="Building AI products.",
            skills=["Python"],
            interests=["AI Agents"],
            source_urls=[
                "https://ai.example.com/about"
            ],
        )

        furniture_founder = Founder(
            startup_id=furniture_startup.id,
            full_name="Test Furniture Founder",
            role="Founder",
            bio="Furniture manufacturing entrepreneur.",
            source_urls=[
                "https://furniture.example.com/about"
            ],
        )

        db.add_all([
            ai_founder,
            furniture_founder,
        ])

        db.commit()

        founder_id = ai_founder.id

    finally:
        db_generator.close()

    demo = client.post(
        f"{BASE_URL}/auth/demo"
    )

    assert demo.status_code == 201

    headers = {
        "Authorization": (
            f"Bearer {demo.json()['access_token']}"
        )
    }

    updated = client.patch(
        f"{BASE_URL}/profile",
        headers=headers,
        json={
            "headline": "AI Engineer",
            "skills": [
                "Python",
                "Machine Learning",
            ],
            "interests": [
                "AI Agents",
                "Generative AI",
            ],
            "preferred_industries": [
                "Artificial Intelligence"
            ],
            "preferred_locations": [
                "Hyderabad"
            ],
        },
    )

    assert updated.status_code == 200

    return client, headers, founder_id


def test_matching_weights_sum_to_one():
    assert sum(
        MATCH_WEIGHTS.values()
    ) == pytest.approx(1.0)


def test_cosine_similarity_identical():
    assert cosine_similarity(
        [1, 0],
        [1, 0],
    ) == pytest.approx(1.0)


def test_cosine_similarity_orthogonal():
    assert cosine_similarity(
        [1, 0],
        [0, 1],
    ) == pytest.approx(0.0)


def test_cosine_similarity_zero_vector():
    assert cosine_similarity(
        [0, 0],
        [1, 0],
    ) == 0.0


def test_skill_overlap_case_insensitive():
    result = find_overlaps(
        ["Python", "React"],
        "python and react",
    )

    assert result == ["Python", "React"]


def test_skill_overlap_no_partial_word():
    result = find_overlaps(
        ["Java"],
        "JavaScript developer",
    )

    assert result == []


def test_ranked_recommendations(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_matches"] == 2

    matches = data["matches"]

    assert matches[0]["startup_name"] == (
        "Test AI Startup"
    )

    assert (
        matches[0]["match_score"]
        > matches[1]["match_score"]
    )

    assert matches[0]["rank"] == 1
    assert matches[1]["rank"] == 2


def test_score_range(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 200

    for match in response.json()["matches"]:
        assert 0 <= match["match_score"] <= 100
        assert 0 <= match["evidence_coverage"] <= 100


def test_missing_background_handling(
    matching_client,
):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 200

    top = response.json()["matches"][0]

    assert top["score_breakdown"]["background"] is None
    assert top["background_matches"] == []
    assert top["evidence_coverage"] < 100


def test_match_explanations(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 200

    top = response.json()["matches"][0]

    assert "Python" in top["shared_skills"]
    assert "AI Agents" in top["aligned_interests"]
    assert top["industry_match"] is True
    assert top["location_match"] is True
    assert len(top["match_reasons"]) > 0


def test_recommendation_limit(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations?limit=1",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_matches"] == 2
    assert len(data["matches"]) == 1


def test_industry_filter(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        params={
            "industry": "Artificial Intelligence"
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_matches"] == 1


def test_location_filter(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        params={"city": "Hyderabad"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_matches"] == 1


def test_minimum_score_filter(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        params={"min_score": 90},
        headers=headers,
    )

    assert response.status_code == 200

    matches = response.json()["matches"]

    assert len(matches) == 1

    assert all(
        match["match_score"] >= 90
        for match in matches
    )


def test_no_matching_results(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        params={"city": "Unknown City"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_matches"] == 0
    assert response.json()["matches"] == []


def test_individual_founder_match(matching_client):
    client, headers, founder_id = matching_client

    response = client.get(
        f"{BASE_URL}/matching/founders/{founder_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["founder_id"] == founder_id


def test_invalid_founder(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/founders/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_matching_methodology(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/methodology",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["explainability"] is True
    assert data["paid_api_required"] is False
    assert data["score_range"] == [0, 100]


def test_unauthorized_matching(client):
    response = client.get(
        f"{BASE_URL}/matching/recommendations"
    )

    assert response.status_code == 401


def test_incomplete_profile_rejected(client):
    registered = client.post(
        f"{BASE_URL}/auth/register",
        json={
            "first_name": "New Candidate",
            "email": "matching@example.com",
            "password": "FounderReachTest123!",
            "consent_accepted": True,
        },
    )

    assert registered.status_code == 201

    headers = {
        "Authorization": (
            f"Bearer {registered.json()['access_token']}"
        )
    }

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 400


def test_invalid_recommendation_limit(
    matching_client,
):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations?limit=0",
        headers=headers,
    )

    assert response.status_code == 422


def test_invalid_minimum_score(matching_client):
    client, headers, _ = matching_client

    response = client.get(
        f"{BASE_URL}/matching/recommendations?min_score=101",
        headers=headers,
    )

    assert response.status_code == 422


def test_embedding_service_failure(
    matching_client,
    monkeypatch,
):
    client, headers, _ = matching_client

    def failing_encoder(texts):
        raise EmbeddingServiceError(
            "Embedding model unavailable."
        )

    monkeypatch.setattr(
        matching_service,
        "encode_texts",
        failing_encoder,
    )

    response = client.get(
        f"{BASE_URL}/matching/recommendations",
        headers=headers,
    )

    assert response.status_code == 503