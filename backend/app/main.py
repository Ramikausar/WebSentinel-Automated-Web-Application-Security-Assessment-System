"""WebSentinel FastAPI application entry point.

Run locally from the ``backend`` directory:
    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import auth, dashboard, health
from app.core.config import DEV_SECRET_KEY, Settings, get_settings
from app.core.database import engine
from app.core.logging_config import configure_logging
from app.models import Base  # noqa: F401 - imported so all ORM models register on Base

logger = logging.getLogger("wesentinel")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()

    if settings.app_env == "development" and (
        settings.secret_key == DEV_SECRET_KEY or settings.secret_key.startswith("change-me")
    ):
        logger.warning(
            "Development SECRET_KEY is in use. Set a strong SECRET_KEY in backend/.env "
            "before any non-local or production use."
        )

    # Initial table creation. Migrations (Alembic) are planned before PostgreSQL deployment.
    Base.metadata.create_all(bind=engine)
    logger.info(
        "%s API started (env=%s, version=%s)",
        settings.app_name,
        settings.app_env,
        settings.app_version,
    )
    yield
    logger.info("%s API stopped", settings.app_name)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory, kept separate from the module-level ``app`` for testability."""
    settings = settings or get_settings()
    configure_logging()

    application = FastAPI(
        title="WebSentinel API",
        description=(
            "REST API for WebSentinel, an automated web application vulnerability scanner "
            "for authorized security assessments."
        ),
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix=settings.api_v1_prefix)
    application.include_router(auth.router, prefix=settings.api_v1_prefix)
    application.include_router(dashboard.router, prefix=settings.api_v1_prefix)

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        # Log the details server-side; never expose stack traces or internals to clients.
        logger.exception("Unhandled error processing %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    return application


app = create_app()
