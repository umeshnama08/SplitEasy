from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings

USER = {"name": "Asha", "email": "asha@example.com", "password": "secret123"}
CREDENTIALS = {"email": USER["email"], "password": USER["password"]}


@pytest.fixture
def registered(client):
    response = client.post("/api/auth/register", json=USER)
    assert response.status_code == 201
    return response.json()


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_register(client):
    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == USER["name"]
    assert body["email"] == USER["email"]
    # Exactly these keys: no password or password_hash.
    assert set(body) == {"id", "name", "email", "created_at"}


def test_register_duplicate_email(client, registered):
    # Different letter case is still the same email.
    response = client.post("/api/auth/register", json={**USER, "email": "ASHA@example.com"})

    assert response.status_code == 409


# parametrize runs the test once per value, like a PHPUnit data provider.
@pytest.mark.parametrize(
    "override",
    [{"password": "12345"}, {"password": "x" * 73}, {"email": "not-an-email"}, {"name": "   "}],
)
def test_register_invalid_input(client, override):
    response = client.post("/api/auth/register", json={**USER, **override})

    assert response.status_code == 422


def test_login_success(client, registered):
    response = client.post("/api/auth/login", json=CREDENTIALS)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


@pytest.mark.parametrize(
    "override",
    [{"password": "wrong-password"}, {"password": "x" * 73}, {"email": "nobody@example.com"}],
)
def test_login_wrong_credentials(client, registered, override):
    response = client.post("/api/auth/login", json={**CREDENTIALS, **override})

    assert response.status_code == 401


def test_me_with_token(client, registered):
    token = client.post("/api/auth/login", json=CREDENTIALS).json()["access_token"]

    response = client.get("/api/auth/me", headers=bearer(token))

    assert response.status_code == 200
    assert response.json() == registered


def test_me_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_with_bad_or_expired_token(client, registered):
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    expired = jwt.encode({"sub": str(registered["id"]), "exp": past}, settings.jwt_secret, algorithm="HS256")
    forged = jwt.encode(
        {"sub": str(registered["id"]), "exp": past + timedelta(hours=1)}, "another-secret-" * 3, algorithm="HS256"
    )

    for token in ["garbage", expired, forged]:
        assert client.get("/api/auth/me", headers=bearer(token)).status_code == 401
