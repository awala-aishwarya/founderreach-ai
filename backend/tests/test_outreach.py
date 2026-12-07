import pytest

from app.main import app as fastapi_app
from app.core.database import get_db
from app.core.config import settings

from app.models.startup import Startup
from app.models.founder import Founder


BASE = "/api/v1/outreach"


@pytest.fixture
def outreach_client(client, monkeypatch):

    monkeypatch.setattr(
        settings, "EMAIL_TEST_MODE", True
    )

    generator = fastapi_app.dependency_overrides[
        get_db
    ]()

    db = next(generator)

    try:

        startup = Startup(
            name="Test AI Startup",
            website="https://example.com",
            domain="example.com",
            description="Building AI Agents using Python",
            industry="Artificial Intelligence",
            city="Bengaluru",
            technologies=["Python", "AI Agents"],
            source_urls=["https://example.com"],
        )

        db.add(startup)
        db.flush()

        founder = Founder(
            startup_id=startup.id,
            full_name="Test Founder",
            role="Co-founder",
            source_urls=["https://example.com/team"],
        )

        db.add(founder)
        db.commit()

        founder_id = founder.id

    finally:
        generator.close()

    response = client.post("/api/v1/auth/demo")

    assert response.status_code == 201

    headers = {
        "Authorization": (
            "Bearer "
            + response.json()["access_token"]
        )
    }

    return client, headers, founder_id


def create_test_draft(context):

    client, headers, founder_id = context

    response = client.post(
        f"{BASE}/drafts/generate",
        headers=headers,
        json={"founder_id": founder_id},
    )

    assert response.status_code == 201

    return response.json()


def test_generate_draft(outreach_client):

    draft = create_test_draft(outreach_client)

    assert draft["status"] == "draft"
    assert draft["version"] == 1


def test_list_drafts(outreach_client):

    client, headers, _ = outreach_client

    create_test_draft(outreach_client)

    response = client.get(
        f"{BASE}/drafts",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_edit_draft(outreach_client):

    client, headers, _ = outreach_client

    draft = create_test_draft(outreach_client)

    response = client.patch(
        f"{BASE}/drafts/{draft['id']}",
        headers=headers,
        json={"subject": "Updated subject"},
    )

    assert response.status_code == 200
    assert response.json()["version"] == 2
    assert len(response.json()["version_history"]) == 1


def test_edit_resets_approval(outreach_client):

    client, headers, _ = outreach_client

    draft = create_test_draft(outreach_client)

    url = f"{BASE}/drafts/{draft['id']}"

    approval = client.post(
        f"{url}/approve",
        headers=headers,
        json={"confirm": True},
    )

    assert approval.status_code == 200

    response = client.patch(
        url,
        headers=headers,
        json={"subject": "Updated subject"},
    )

    assert response.json()["status"] == "draft"
    assert response.json()["approved_at"] is None


def test_unapproved_send_blocked(outreach_client):

    client, headers, _ = outreach_client

    draft = create_test_draft(outreach_client)

    response = client.post(
        f"{BASE}/drafts/{draft['id']}/send",
        headers=headers,
        json={"confirm": True},
    )

    assert response.status_code == 409


def test_delivery_and_duplicate_protection(
    outreach_client,
):

    client, headers, _ = outreach_client

    draft = create_test_draft(outreach_client)

    url = f"{BASE}/drafts/{draft['id']}"

    approval = client.post(
        f"{url}/approve",
        headers=headers,
        json={"confirm": True},
    )

    assert approval.status_code == 200

    response = client.post(
        f"{url}/send",
        headers=headers,
        json={"confirm": True},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "simulated"
    assert response.json()["actual_email_sent"] is False

    duplicate = client.post(
        f"{url}/send",
        headers=headers,
        json={"confirm": True},
    )

    assert duplicate.status_code == 409

    events = client.get(
        f"{url}/events",
        headers=headers,
    )

    assert events.status_code == 200
    assert len(events.json()) == 1
    assert events.json()[0]["is_test"] is True


def test_cross_user_access(outreach_client):

    client, headers, _ = outreach_client

    draft = create_test_draft(outreach_client)

    other = client.post("/api/v1/auth/demo")

    other_headers = {
        "Authorization": (
            "Bearer "
            + other.json()["access_token"]
        )
    }

    response = client.get(
        f"{BASE}/drafts/{draft['id']}",
        headers=other_headers,
    )

    assert response.status_code == 404


def test_unauthorized_access(client):

    response = client.get(f"{BASE}/drafts")

    assert response.status_code == 401


def test_follow_up_without_interaction(
    outreach_client,
):

    client, headers, founder_id = outreach_client

    response = client.post(
        f"{BASE}/drafts/generate",
        headers=headers,
        json={
            "founder_id": founder_id,
            "draft_type": "follow_up",
        },
    )

    assert response.status_code == 409