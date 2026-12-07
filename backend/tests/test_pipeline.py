import pytest

from app.main import app as fastapi_app
from app.core.database import get_db
from app.models.startup import Startup
from app.models.founder import Founder


BASE = "/api/v1/pipeline"


@pytest.fixture
def pipeline_client(client):

    generator = fastapi_app.dependency_overrides[get_db]()
    db = next(generator)

    try:
        startup = Startup(
            name="Pipeline Test AI",
            website="https://example.com",
            domain="example.com",
            description="AI software development",
            industry="Artificial Intelligence",
            city="Hyderabad",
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
            "Bearer " + response.json()["access_token"]
        )
    }

    return client, headers, founder_id


def create_record(context):

    client, headers, founder_id = context

    response = client.post(
        BASE,
        headers=headers,
        json={
            "founder_id": founder_id,
            "stage": "contacted",
            "confirm_manual_record": True,
        },
    )

    assert response.status_code == 201

    return response.json()


def test_create_record(pipeline_client):

    record = create_record(pipeline_client)

    assert record["stage"] == "contacted"
    assert len(record["status_history"]) == 1


def test_list_records(pipeline_client):

    client, headers, _ = pipeline_client

    create_record(pipeline_client)

    response = client.get(BASE, headers=headers)

    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_update_stage(pipeline_client):

    client, headers, _ = pipeline_client
    record = create_record(pipeline_client)

    response = client.patch(
        f"{BASE}/{record['id']}",
        headers=headers,
        json={"stage": "replied"},
    )

    assert response.status_code == 200
    assert response.json()["stage"] == "replied"
    assert len(response.json()["status_history"]) == 2


def test_update_notes(pipeline_client):

    client, headers, _ = pipeline_client
    record = create_record(pipeline_client)

    response = client.patch(
        f"{BASE}/{record['id']}",
        headers=headers,
        json={
            "notes": "Introductory discussion",
            "next_action": "Schedule meeting",
        },
    )

    assert response.status_code == 200
    assert response.json()["notes"] == "Introductory discussion"
    assert response.json()["next_action"] == "Schedule meeting"


def test_duplicate_record(pipeline_client):

    client, headers, founder_id = pipeline_client

    create_record(pipeline_client)

    response = client.post(
        BASE,
        headers=headers,
        json={
            "founder_id": founder_id,
            "confirm_manual_record": True,
        },
    )

    assert response.status_code == 409


def test_invalid_stage(pipeline_client):

    client, headers, _ = pipeline_client
    record = create_record(pipeline_client)

    response = client.patch(
        f"{BASE}/{record['id']}",
        headers=headers,
        json={"stage": "invalid"},
    )

    assert response.status_code == 422


def test_pipeline_summary(pipeline_client):

    client, headers, _ = pipeline_client

    create_record(pipeline_client)

    response = client.get(
        f"{BASE}/summary",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_tracked"] == 1
    assert data["stage_counts"]["contacted"] == 1
    assert data["founder_emails_sent_by_app"] == 0


def test_stage_filter(pipeline_client):

    client, headers, _ = pipeline_client

    create_record(pipeline_client)

    response = client.get(
        f"{BASE}?stage=replied",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0


def test_cross_user_access(pipeline_client):

    client, headers, _ = pipeline_client

    record = create_record(pipeline_client)

    other = client.post("/api/v1/auth/demo")

    other_headers = {
        "Authorization": (
            "Bearer " + other.json()["access_token"]
        )
    }

    response = client.get(
        f"{BASE}/{record['id']}",
        headers=other_headers,
    )

    assert response.status_code == 404


def test_delete_record(pipeline_client):

    client, headers, _ = pipeline_client
    record = create_record(pipeline_client)

    response = client.delete(
        f"{BASE}/{record['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    response = client.get(
        f"{BASE}/{record['id']}",
        headers=headers,
    )

    assert response.status_code == 404


def test_unauthorized_access(client):

    response = client.get(BASE)

    assert response.status_code == 401


def test_manual_confirmation_required(pipeline_client):

    client, headers, founder_id = pipeline_client

    response = client.post(
        BASE,
        headers=headers,
        json={"founder_id": founder_id},
    )

    assert response.status_code == 422