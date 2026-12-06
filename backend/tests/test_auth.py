BASE_URL = "/api/v1/auth"

TEST_USER = {
    "first_name": "Test User",
    "email": "test@example.com",
    "password": "FounderReachTest123!",
    "consent_accepted": True,
}


def register_user(client):
    return client.post(
        f"{BASE_URL}/register",
        json=TEST_USER,
    )


def auth_headers(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def test_register_user(client):
    response = register_user(client)

    assert response.status_code == 201

    data = response.json()

    assert "access_token" in data
    assert data["user"]["email"] == TEST_USER["email"]
    assert data["user"]["consent_accepted"] is True
    assert data["user"]["is_demo"] is False
    assert "password_hash" not in data["user"]


def test_duplicate_registration(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 409


def test_weak_password(client):
    payload = {
        **TEST_USER,
        "password": "123",
    }

    response = client.post(
        f"{BASE_URL}/register",
        json=payload,
    )

    assert response.status_code == 422


def test_registration_without_consent(client):
    payload = {
        **TEST_USER,
        "consent_accepted": False,
    }

    response = client.post(
        f"{BASE_URL}/register",
        json=payload,
    )

    assert response.status_code == 422


def test_login_success(client):
    register_user(client)

    response = client.post(
        f"{BASE_URL}/login",
        json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"],
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_password(client):
    register_user(client)

    response = client.post(
        f"{BASE_URL}/login",
        json={
            "email": TEST_USER["email"],
            "password": "IncorrectPassword123!",
        },
    )

    assert response.status_code == 401


def test_protected_endpoint_without_token(client):
    response = client.get(
        f"{BASE_URL}/me"
    )

    assert response.status_code == 401


def test_protected_endpoint_invalid_token(client):
    response = client.get(
        f"{BASE_URL}/me",
        headers=auth_headers("invalid-token"),
    )

    assert response.status_code == 401


def test_get_current_user(client):
    registration = register_user(client)

    token = registration.json()["access_token"]

    response = client.get(
        f"{BASE_URL}/me",
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert response.json()["email"] == TEST_USER["email"]


def test_update_user(client):
    registration = register_user(client)

    token = registration.json()["access_token"]

    response = client.patch(
        f"{BASE_URL}/me",
        headers=auth_headers(token),
        json={
            "first_name": "Updated User",
            "theme": "dark",
        },
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Updated User"
    assert response.json()["theme"] == "dark"


def test_demo_access(client):
    response = client.post(
        f"{BASE_URL}/demo"
    )

    assert response.status_code == 201
    assert response.json()["user"]["is_demo"] is True


def test_demo_session_isolation(client):
    first = client.post(
        f"{BASE_URL}/demo"
    ).json()

    second = client.post(
        f"{BASE_URL}/demo"
    ).json()

    assert first["user"]["id"] != second["user"]["id"]
    assert first["access_token"] != second["access_token"]


def test_delete_account_wrong_password(client):
    registration = register_user(client)

    token = registration.json()["access_token"]

    response = client.request(
        "DELETE",
        f"{BASE_URL}/me",
        headers=auth_headers(token),
        json={
            "confirm": True,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 403


def test_delete_account(client):
    registration = register_user(client)

    token = registration.json()["access_token"]

    response = client.request(
        "DELETE",
        f"{BASE_URL}/me",
        headers=auth_headers(token),
        json={
            "confirm": True,
            "password": TEST_USER["password"],
        },
    )

    assert response.status_code == 200

    protected_response = client.get(
        f"{BASE_URL}/me",
        headers=auth_headers(token),
    )

    assert protected_response.status_code == 401