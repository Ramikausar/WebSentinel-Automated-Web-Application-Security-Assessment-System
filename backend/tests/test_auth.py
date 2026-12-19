"""API tests for Module 1 - User Authentication (AUTH-01 ... AUTH-10)."""

from __future__ import annotations

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.core.security import create_access_token, verify_password
from app.models.user import User

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"

VALID_USER = {
    "full_name": "Kausar Rami",
    "email": "kausar@example.com",
    "password": "A-strong-password-123",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def register(client, **overrides):
    return client.post(REGISTER_URL, json={**VALID_USER, **overrides})


def login(client, email=VALID_USER["email"], password=VALID_USER["password"]):
    return client.post(LOGIN_URL, json={"email": email, "password": password})


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def register_and_login(client, **overrides) -> tuple[dict, str]:
    register_response = register(client, **overrides)
    assert register_response.status_code == 201
    login_response = login(
        client,
        email=overrides.get("email", VALID_USER["email"]),
        password=overrides.get("password", VALID_USER["password"]),
    )
    assert login_response.status_code == 200
    return register_response.json(), login_response.json()["access_token"]


# ---------------------------------------------------------------------------
# AUTH-01: Registration
# ---------------------------------------------------------------------------


def test_register_creates_user_without_exposing_password_fields(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert set(body.keys()) == {"id", "full_name", "email", "created_at"}
    assert isinstance(body["id"], int) and body["id"] > 0
    assert body["full_name"] == "Kausar Rami"
    assert body["email"] == "kausar@example.com"
    assert body["created_at"].endswith("Z")
    assert "password" not in response.text.lower()


def test_register_normalizes_email_and_full_name(client):
    response = register(
        client,
        full_name="  Kausar   Rami  ",
        email="Kausar@Example.COM",
    )

    assert response.status_code == 201
    body = response.json()
    assert body["full_name"] == "Kausar Rami"
    assert body["email"] == "kausar@example.com"


# ---------------------------------------------------------------------------
# AUTH-02: Duplicate email
# ---------------------------------------------------------------------------


def test_register_rejects_duplicate_email_case_insensitively(client, db_session):
    assert register(client).status_code == 201

    duplicate = register(client, email="KAUSAR@example.com", full_name="Another Person")

    assert duplicate.status_code == 409
    assert duplicate.json() == {
        "detail": {
            "code": "EMAIL_TAKEN",
            "message": "An account with this email already exists.",
        }
    }
    assert db_session.scalar(select(func.count()).select_from(User)) == 1


# ---------------------------------------------------------------------------
# AUTH-03: Validation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("overrides", "expected_field"),
    [
        ({"email": "not-an-email"}, "email"),
        ({"email": "missing-domain@example"}, "email"),
        ({"password": "short7!"}, "password"),
        ({"password": "x" * 129}, "password"),
        ({"password": "        "}, "password"),
        ({"full_name": "A"}, "full_name"),
        ({"full_name": "   "}, "full_name"),
        ({"full_name": "x" * 121}, "full_name"),
    ],
)
def test_register_rejects_invalid_input(client, overrides, expected_field):
    response = register(client, **overrides)

    assert response.status_code == 422
    fields = [error["loc"][-1] for error in response.json()["detail"]]
    assert expected_field in fields


def test_register_rejects_missing_fields(client):
    response = client.post(REGISTER_URL, json={"email": "missing@example.com"})

    assert response.status_code == 422
    fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert {"full_name", "password"} <= fields


def test_register_rejects_unknown_fields(client):
    response = register(client, is_active=False, is_admin=True)

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# AUTH-04: Password storage
# ---------------------------------------------------------------------------


def test_password_is_stored_only_as_argon2id_hash(client, db_session):
    user_id = register(client).json()["id"]

    stored = db_session.get(User, user_id)

    assert stored is not None
    assert stored.hashed_password != VALID_USER["password"]
    assert stored.hashed_password.startswith("$argon2id$")
    assert verify_password(VALID_USER["password"], stored.hashed_password) is True
    assert stored.is_active is True


# ---------------------------------------------------------------------------
# AUTH-05: Login
# ---------------------------------------------------------------------------


def test_login_returns_token_and_user(client):
    created = register(client).json()

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    assert isinstance(body["access_token"], str) and body["access_token"].count(".") == 2
    assert body["user"] == created
    assert "password" not in response.text.lower()


def test_login_email_is_case_insensitive(client):
    register(client)

    response = login(client, email="KAUSAR@Example.COM")

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "kausar@example.com"


# ---------------------------------------------------------------------------
# AUTH-06: Invalid credentials
# ---------------------------------------------------------------------------


def test_login_wrong_password_and_unknown_email_return_identical_generic_error(client):
    register(client)

    wrong_password = login(client, password="totally-wrong-password")
    unknown_email = login(client, email="nobody@example.com", password="totally-wrong-password")

    for response in (wrong_password, unknown_email):
        assert response.status_code == 401
        assert response.headers.get("WWW-Authenticate") == "Bearer"

    assert wrong_password.json() == unknown_email.json() == {
        "detail": {"code": "INVALID_CREDENTIALS", "message": "Invalid email or password."}
    }


def test_login_rejects_extra_fields(client):
    register(client)

    response = client.post(
        LOGIN_URL,
        json={"email": VALID_USER["email"], "password": VALID_USER["password"], "remember": True},
    )

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# AUTH-07 / AUTH-08: Current user and token validation
# ---------------------------------------------------------------------------


def test_me_returns_current_user_for_valid_token(client):
    created, token = register_and_login(client)

    response = client.get(ME_URL, headers=auth_header(token))

    assert response.status_code == 200
    assert response.json() == created


def test_me_without_token_is_401(client):
    response = client.get(ME_URL)

    assert response.status_code == 401
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert response.json()["detail"]["code"] == "NOT_AUTHENTICATED"


@pytest.mark.parametrize(
    "headers",
    [
        {"Authorization": "Bearer not-a-jwt"},
        {"Authorization": "Bearer aaa.bbb.ccc"},
        {"Authorization": "Token something"},
        {"Authorization": "Basic dXNlcjpwYXNz"},
        {"Authorization": "Bearer "},
    ],
)
def test_me_rejects_invalid_authorization_headers(client, headers):
    response = client.get(ME_URL, headers=headers)

    assert response.status_code == 401
    assert response.headers.get("WWW-Authenticate") == "Bearer"


def test_me_rejects_tampered_token(client):
    _, token = register_and_login(client)
    tampered = token[:-3] + ("xyz" if not token.endswith("xyz") else "abc")

    response = client.get(ME_URL, headers=auth_header(tampered))

    assert response.status_code == 401


def test_me_rejects_expired_token(client):
    created, _ = register_and_login(client)
    expired_token, _ = create_access_token(created["id"], expires_delta=timedelta(seconds=-10))

    response = client.get(ME_URL, headers=auth_header(expired_token))

    assert response.status_code == 401


def test_me_rejects_token_for_nonexistent_user(client):
    token, _ = create_access_token(999_999)

    response = client.get(ME_URL, headers=auth_header(token))

    assert response.status_code == 401


def test_inactive_user_cannot_login_or_use_existing_token(client, db_session):
    created, token = register_and_login(client)
    user = db_session.get(User, created["id"])
    user.is_active = False
    db_session.commit()

    me_response = client.get(ME_URL, headers=auth_header(token))
    login_response = login(client)

    assert me_response.status_code == 401
    assert login_response.status_code == 401
    assert login_response.json()["detail"]["code"] == "INVALID_CREDENTIALS"


# ---------------------------------------------------------------------------
# AUTH-09 / AUTH-10: Protected routes and logout
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("method,url", [("GET", ME_URL), ("POST", LOGOUT_URL)])
def test_protected_auth_routes_require_authentication(client, method, url):
    response = client.request(method, url)

    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "NOT_AUTHENTICATED"


def test_logout_acknowledges_and_token_remains_stateless(client):
    _, token = register_and_login(client)

    logout_response = client.post(LOGOUT_URL, headers=auth_header(token))

    assert logout_response.status_code == 200
    assert logout_response.json() == {
        "message": "Logged out. Discard the access token on the client."
    }
    # JWTs are stateless: the server does not keep a revocation list, so the
    # token stays valid until expiry. The frontend discards it on logout.
    assert client.get(ME_URL, headers=auth_header(token)).status_code == 200


def test_authorization_header_scheme_is_case_insensitive(client):
    _, token = register_and_login(client)

    response = client.get(ME_URL, headers={"Authorization": f"bEaReR {token}"})

    assert response.status_code == 200
