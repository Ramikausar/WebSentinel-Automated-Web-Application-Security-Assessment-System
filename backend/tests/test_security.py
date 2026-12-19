"""Unit tests for password hashing, JWT handling, and settings validation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from pydantic import ValidationError

from app.core.config import DEV_SECRET_KEY, Settings, get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


# ---------------------------------------------------------------------------
# Password hashing (AUTH-04 support)
# ---------------------------------------------------------------------------


def test_hash_password_uses_argon2id_and_verifies():
    hashed = hash_password("A-strong-password-123")

    assert hashed != "A-strong-password-123"
    assert hashed.startswith("$argon2id$")
    assert verify_password("A-strong-password-123", hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_hash_password_uses_unique_salts():
    first = hash_password("same-password")
    second = hash_password("same-password")

    assert first != second
    assert verify_password("same-password", first) is True
    assert verify_password("same-password", second) is True


def test_verify_password_rejects_malformed_hash():
    assert verify_password("anything", "not-a-valid-hash") is False
    assert verify_password("anything", "") is False


# ---------------------------------------------------------------------------
# JWT handling
# ---------------------------------------------------------------------------


def test_create_and_decode_access_token_roundtrip():
    token, expires_in = create_access_token(42)

    payload = decode_access_token(token)

    assert isinstance(token, str) and token.count(".") == 2
    assert expires_in == get_settings().access_token_expire_minutes * 60
    assert payload["sub"] == "42"
    assert payload["type"] == "access"
    assert "jti" in payload


def test_expired_token_is_rejected():
    token, expires_in = create_access_token(7, expires_delta=timedelta(seconds=-5))

    assert expires_in == -5
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_tampered_token_is_rejected():
    token, _ = create_access_token(7)
    header, payload, signature = token.split(".")
    tampered = ".".join([header, payload, signature[:-2] + ("AA" if not signature.endswith("AA") else "BB")])

    with pytest.raises(jwt.PyJWTError):
        decode_access_token(tampered)


def test_token_signed_with_another_secret_is_rejected():
    now = datetime.now(timezone.utc)
    forged = jwt.encode(
        {"sub": "1", "iat": now, "exp": now + timedelta(minutes=5), "type": "access"},
        "a-different-secret-key-that-is-not-ours-0123456789",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(forged)


def test_token_with_wrong_type_is_rejected():
    settings = get_settings()
    now = datetime.now(timezone.utc)
    wrong_type = jwt.encode(
        {"sub": "1", "iat": now, "exp": now + timedelta(minutes=5), "type": "refresh"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(wrong_type)


def test_token_missing_required_claims_is_rejected():
    settings = get_settings()
    now = datetime.now(timezone.utc)
    incomplete = jwt.encode(
        {"sub": "1", "exp": now + timedelta(minutes=5)},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )

    with pytest.raises(jwt.MissingRequiredClaimError):
        decode_access_token(incomplete)


# ---------------------------------------------------------------------------
# Settings validation (FND-02 support)
# ---------------------------------------------------------------------------


def _settings(**overrides) -> Settings:
    return Settings(_env_file=None, **overrides)


def test_development_allows_builtin_dev_secret():
    settings = _settings(app_env="development", secret_key=DEV_SECRET_KEY)

    assert settings.secret_key == DEV_SECRET_KEY
    assert settings.is_production is False
    # The built-in default is only used when no SECRET_KEY is configured.
    assert Settings.model_fields["secret_key"].default == DEV_SECRET_KEY


@pytest.mark.parametrize(
    "weak_secret",
    [
        DEV_SECRET_KEY,
        "change-me-generate-a-long-random-secret-at-least-32-chars",
        "too-short-but-random",
        "",
    ],
)
def test_production_rejects_placeholder_or_weak_secret(weak_secret):
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        _settings(app_env="production", secret_key=weak_secret)


def test_production_accepts_strong_secret():
    strong = "f3b1c9a7d2e84f60b5a1c3d7e9f2a4b6c8d0e1f3a5b7c9d1e3f5a7b9c1d3e5f7"
    settings = _settings(app_env="production", secret_key=strong)

    assert settings.is_production is True
    assert settings.secret_key == strong


def test_cors_origins_are_parsed_into_clean_list():
    settings = _settings(cors_origins="http://localhost:5173, http://127.0.0.1:5173 ,")

    assert settings.cors_origins_list == ["http://localhost:5173", "http://127.0.0.1:5173"]
