import pytest

from app.main import app as fastapi_app
from app.core.database import get_db
from app.models.startup import Startup
from app.models.founder import Founder


BASE_URL = "/api/v1"


@pytest.fixture
def discovery_client(client):
    db_generator = fastapi_app.dependency_overrides[
        get_db
    ]()

    db = next(db_generator)

    try:
        startup = Startup(
            name="Test AI Startup",
            website="https://example.com",
            domain="example.com",
            description="AI-powered developer tools",
            industry="Artificial Intelligence",
            city="Hyderabad",
            country="India",
            technologies=["Python", "AI Agents"],
            tags=["SaaS"],
            source_urls=["https://example.com"],
        )

        db.add(startup)
        db.flush()

        founder = Founder(
            startup_id=startup.id,
            full_name="Test Founder",
            role="Co-founder",
            bio="Founder of Test AI Startup",
            source_urls=["https://example.com"],
        )

        db.add(founder)
        db.commit()

        startup_id = startup.id
        founder_id = founder.id

    finally:
        db_generator.close()

    response = client.post(
        f"{BASE_URL}/auth/demo"
    )

    assert response.status_code == 201

    token = response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    return client, headers, startup_id, founder_id


def test_list_startups(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_startup_search(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups",
        params={"search": "Test AI"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_startup_industry_filter(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups",
        params={"industry": "Artificial Intelligence"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_startup_filters(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups/filters",
        headers=headers,
    )

    assert response.status_code == 200
    assert "Hyderabad" in response.json()["cities"]


def test_startup_details(discovery_client):
    client, headers, startup_id, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups/{startup_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test AI Startup"


def test_list_founders(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/founders",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_founder_details(discovery_client):
    client, headers, _, founder_id = discovery_client

    response = client.get(
        f"{BASE_URL}/founders/{founder_id}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["full_name"] == "Test Founder"
    assert data["startup"]["name"] == "Test AI Startup"


def test_founder_startup_filter(discovery_client):
    client, headers, startup_id, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/founders",
        params={"startup_id": startup_id},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_founder_associated_startup(discovery_client):
    client, headers, _, founder_id = discovery_client

    response = client.get(
        f"{BASE_URL}/founders/{founder_id}/startup",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test AI Startup"


def test_pagination(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/founders",
        params={"page": 1, "page_size": 1},
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["total_pages"] == 1


def test_invalid_pagination(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/founders",
        params={"page": 0},
        headers=headers,
    )

    assert response.status_code == 422


def test_founder_not_found(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/founders/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_startup_not_found(discovery_client):
    client, headers, _, _ = discovery_client

    response = client.get(
        f"{BASE_URL}/startups/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_unauthorized_discovery(client):
    response = client.get(
        f"{BASE_URL}/founders"
    )

    assert response.status_code == 401