"""Password hashing (Argon2id) and JWT access-token helpers."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

# PasswordHash.recommended() uses Argon2id with sensible parameters.
_password_hash = PasswordHash.recommended()

# A pre-computed hash used to equalize response time when an email does not exist.
_DUMMY_HASH = _password_hash.hash("wesentinel-dummy-password-for-timing")

ACCESS_TOKEN_TYPE = "access"


def hash_password(password: str) -> str:
    """Return an Argon2id hash for the given plaintext password."""
    return _password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True when the plaintext password matches the stored hash."""
    try:
        return _password_hash.verify(plain_password, hashed_password)
    except Exception:
        # Malformed or unknown hash formats must never crash authentication.
        return False


def verify_dummy_password(plain_password: str) -> None:
    """Burn comparable CPU time when no user exists, reducing email-enumeration timing leaks."""
    verify_password(plain_password, _DUMMY_HASH)


def create_access_token(
    subject: str | int,
    expires_delta: timedelta | None = None,
) -> tuple[str, int]:
    """Create a signed JWT access token.

    Returns ``(token, expires_in_seconds)``. ``expires_delta`` is mainly useful
    for tests; normal callers use the configured lifetime.
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    delta = expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    expire = now + delta
    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
        "type": ACCESS_TOKEN_TYPE,
        "jti": uuid.uuid4().hex,
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token, int(delta.total_seconds())


def decode_access_token(token: str) -> dict:
    """Decode and validate an access token.

    Raises ``jwt.PyJWTError`` (or a subclass such as ``ExpiredSignatureError``)
    when the token is invalid, tampered with, or expired.
    """
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.jwt_algorithm],
        options={"require": ["exp", "iat", "sub", "type"]},
    )
    if payload.get("type") != ACCESS_TOKEN_TYPE:
        raise jwt.InvalidTokenError("Unexpected token type")
    return payload
