"""Authentication business logic (registration and credential verification)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_dummy_password, verify_password
from app.models.user import User
from app.schemas.auth import RegisterRequest, normalize_email


class EmailAlreadyRegisteredError(Exception):
    """Raised when registering an email that already belongs to an account."""


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == normalize_email(email)))


def register_user(db: Session, payload: RegisterRequest) -> User:
    """Create a new user with an Argon2id-hashed password."""
    email = normalize_email(payload.email)
    if get_user_by_email(db, email) is not None:
        raise EmailAlreadyRegisteredError

    user = User(
        email=email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # Handles a concurrent registration racing on the unique email index.
        db.rollback()
        raise EmailAlreadyRegisteredError from None
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    """Return the user when the credentials are valid, otherwise None.

    The same generic failure is used for unknown emails, wrong passwords, and
    inactive accounts so callers cannot tell them apart.
    """
    user = get_user_by_email(db, email)
    if user is None:
        # Spend similar CPU time to avoid leaking whether the email exists.
        verify_dummy_password(password)
        return None

    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user
