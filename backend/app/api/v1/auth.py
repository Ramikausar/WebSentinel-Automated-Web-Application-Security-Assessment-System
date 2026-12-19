"""Authentication endpoints (Module 1)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser, DbSession
from app.core.config import get_settings
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    TokenResponse,
    UserRead,
)
from app.services import auth_service
from app.services.auth_service import EmailAlreadyRegisteredError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _duplicate_email_error() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "EMAIL_TAKEN",
            "message": "An account with this email already exists.",
        },
    )


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
    responses={409: {"description": "Email is already registered (EMAIL_TAKEN)"}},
)
def register(payload: RegisterRequest, db: DbSession) -> User:
    try:
        user = auth_service.register_user(db, payload)
    except EmailAlreadyRegisteredError:
        raise _duplicate_email_error() from None

    logger.info("New user registered: id=%s", user.id)
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive a JWT access token",
    responses={401: {"description": "Invalid credentials (INVALID_CREDENTIALS)"}},
)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    user = auth_service.authenticate_user(db, payload.email, payload.password)
    if user is None:
        # Generic message for unknown email, wrong password, and inactive accounts.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_CREDENTIALS", "message": "Invalid email or password."},
            headers={"WWW-Authenticate": "Bearer"},
        )

    token, expires_in = create_access_token(user.id)
    logger.info("User logged in: id=%s", user.id)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=UserRead.model_validate(user),
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Acknowledge logout (client discards the stateless access token)",
)
def logout(_current_user: CurrentUser) -> MessageResponse:
    return MessageResponse(message="Logged out. Discard the access token on the client.")


@router.get(
    "/me",
    response_model=UserRead,
    summary="Return the currently authenticated user",
)
def read_current_user(current_user: CurrentUser) -> User:
    return current_user
