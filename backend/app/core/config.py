"""Application configuration loaded from environment variables / backend/.env.

All secrets and environment-specific values come from here so they are never
hardcoded in application modules.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Built-in development secret. It is only acceptable while APP_ENV=development.
DEV_SECRET_KEY = "dev-insecure-secret-change-me-in-env-file-0123456789"

MIN_PRODUCTION_SECRET_LENGTH = 32


class Settings(BaseSettings):
    """Typed application settings.

    Values are read from environment variables first, then from ``backend/.env``
    (when present). Unknown variables in ``.env`` are ignored so the file can
    hold settings for later phases without breaking the app.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application -------------------------------------------------------
    app_name: str = "WebSentinel"
    app_version: str = "0.1.0"
    app_env: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"

    # --- Authentication ----------------------------------------------------
    secret_key: str = DEV_SECRET_KEY
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=60, ge=1, le=1440)

    # --- Database ----------------------------------------------------------
    database_url: str = "sqlite:///./data/wesentinel.db"

    # --- CORS --------------------------------------------------------------
    # Comma-separated list of allowed frontend origins.
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # --- Lab / scanning options (consumed from Phase 2 onwards) ------------
    allow_private_targets: bool = False
    lab_allowed_ports: str = "3000,8082"

    # --- OWASP ZAP integration (consumed from Module 9) --------------------
    zap_enabled: bool = False
    zap_api_url: str = "http://127.0.0.1:8090"
    zap_api_key: str = ""

    @model_validator(mode="after")
    def _validate_secret_key(self) -> "Settings":
        if self.app_env == "production":
            weak = (
                self.secret_key == DEV_SECRET_KEY
                or self.secret_key.lower().startswith("change-me")
                or len(self.secret_key) < MIN_PRODUCTION_SECRET_LENGTH
            )
            if weak:
                raise ValueError(
                    "SECRET_KEY must be set to a unique random value of at least "
                    f"{MIN_PRODUCTION_SECRET_LENGTH} characters when APP_ENV=production."
                )
        return self

    @property
    def cors_origins_list(self) -> list[str]:
        """Return the CORS allowlist as a clean list of origins."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached settings instance for this process."""
    return Settings()
