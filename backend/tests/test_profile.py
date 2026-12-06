from pathlib import Path

import pytest

from app.core.config import settings


BASE_URL = "/api/v1"


SAMPLE_RESUME = b"""
John Smith
Hyderabad, India

EDUCATION
B.Tech Computer Science

EXPERIENCE
Python Developer Intern

SKILLS
Python, FastAPI, React, SQL

PROJECTS
AI appointment scheduling application

INTERESTS
Generative AI
"""


@pytest.fixture
def profile_client(
    client,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "UPLOAD_DIR",
        tmp_path,
    )

    response = client.post(
        f"{BASE_URL}/auth/register",
        json={
            "first_name": "John",
            "email": "profile@example.com",
            "password": "FounderReachTest123!",
            "consent_accepted": True,
        },
    )

    assert response.status_code == 201

    token = response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    return client, headers


def test_get_candidate_profile(profile_client):
    client, headers = profile_client

    response = client.get(
        f"{BASE_URL}/profile",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "John"


def test_initial_profile_status(profile_client):
    client, headers = profile_client

    response = client.get(
        f"{BASE_URL}/profile/status",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["completion_percentage"] == 8
    assert data["has_resume"] is False
    assert data["ready_for_matching"] is False


def test_update_candidate_profile(profile_client):
    client, headers = profile_client

    response = client.patch(
        f"{BASE_URL}/profile",
        headers=headers,
        json={
            "full_name": "John Smith",
            "skills": ["Python", "FastAPI"],
            "target_roles": ["AI Engineer"],
            "work_mode": "remote",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["full_name"] == "John Smith"
    assert "Python" in data["skills"]
    assert data["work_mode"] == "remote"


def test_invalid_work_mode(profile_client):
    client, headers = profile_client

    response = client.patch(
        f"{BASE_URL}/profile",
        headers=headers,
        json={"work_mode": "invalid"},
    )

    assert response.status_code == 422


def test_resume_upload(profile_client):
    client, headers = profile_client

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                SAMPLE_RESUME,
                "text/plain",
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["extracted_text_length"] > 20

    assert (
        data["extracted_profile"]["full_name"]
        == "John Smith"
    )

    assert (
        "Python"
        in data["extracted_profile"]["skills"]
    )


def test_resume_upload_does_not_overwrite_profile(
    profile_client,
):
    client, headers = profile_client

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                SAMPLE_RESUME,
                "text/plain",
            )
        },
    )

    assert response.status_code == 200

    profile = client.get(
        f"{BASE_URL}/profile",
        headers=headers,
    ).json()

    assert profile["full_name"] == "John"
    assert profile["skills"] == []


def test_unsupported_resume_format(profile_client):
    client, headers = profile_client

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.exe",
                b"Invalid file",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 415


def test_empty_resume_upload(profile_client):
    client, headers = profile_client

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_oversized_resume_upload(
    profile_client,
    monkeypatch,
):
    client, headers = profile_client

    monkeypatch.setattr(
        settings,
        "MAX_UPLOAD_SIZE_MB",
        1,
    )

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                b"A" * (1024 * 1024 + 1),
                "text/plain",
            )
        },
    )

    assert response.status_code == 413


def test_delete_resume_retains_profile(profile_client):
    client, headers = profile_client

    updated = client.patch(
        f"{BASE_URL}/profile",
        headers=headers,
        json={"skills": ["Python"]},
    )

    assert updated.status_code == 200

    uploaded = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                SAMPLE_RESUME,
                "text/plain",
            )
        },
    )

    assert uploaded.status_code == 200

    deleted = client.delete(
        f"{BASE_URL}/profile/resume",
        headers=headers,
    )

    assert deleted.status_code == 200
    assert deleted.json()["profile_retained"] is True

    status = client.get(
        f"{BASE_URL}/profile/status",
        headers=headers,
    ).json()

    assert status["has_resume"] is False
    assert status["ready_for_matching"] is True

    profile = client.get(
        f"{BASE_URL}/profile",
        headers=headers,
    ).json()

    assert profile["skills"] == ["Python"]

    assert not list(
        Path(settings.UPLOAD_DIR).rglob("*.txt")
    )


def test_profile_isolation(profile_client):
    client, headers = profile_client

    updated = client.patch(
        f"{BASE_URL}/profile",
        headers=headers,
        json={
            "full_name": "Private Candidate",
            "skills": ["Private Test Skill"],
        },
    )

    assert updated.status_code == 200

    demo = client.post(
        f"{BASE_URL}/auth/demo"
    )

    assert demo.status_code == 201

    demo_headers = {
        "Authorization": (
            f"Bearer {demo.json()['access_token']}"
        )
    }

    demo_profile = client.get(
        f"{BASE_URL}/profile",
        headers=demo_headers,
    ).json()

    assert demo_profile["full_name"] != "Private Candidate"

    assert (
        "Private Test Skill"
        not in demo_profile["skills"]
    )


def test_demo_resume_upload_rejected(client):
    demo = client.post(
        f"{BASE_URL}/auth/demo"
    )

    assert demo.status_code == 201

    headers = {
        "Authorization": (
            f"Bearer {demo.json()['access_token']}"
        )
    }

    response = client.post(
        f"{BASE_URL}/profile/resume",
        headers=headers,
        files={
            "file": (
                "resume.txt",
                SAMPLE_RESUME,
                "text/plain",
            )
        },
    )

    assert response.status_code == 403


def test_unauthorized_profile_access(client):
    response = client.get(
        f"{BASE_URL}/profile"
    )

    assert response.status_code == 401