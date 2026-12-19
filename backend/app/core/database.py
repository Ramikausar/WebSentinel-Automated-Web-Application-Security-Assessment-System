"""SQLAlchemy engine / session setup.

SQLite is the default database. The same code works with PostgreSQL by changing
``DATABASE_URL`` (e.g. ``postgresql+psycopg://user:pass@host/db``) because only
portable SQLAlchemy types and no SQLite-specific SQL are used.
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def build_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine, preparing the SQLite data directory if needed."""
    url = make_url(database_url)
    connect_args: dict[str, object] = {}

    if url.get_backend_name() == "sqlite":
        # FastAPI may hand requests to worker threads; SQLite needs this flag.
        connect_args["check_same_thread"] = False
        if url.database and ":memory:" not in database_url:
            Path(url.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)

    return create_engine(database_url, connect_args=connect_args, pool_pre_ping=True)


engine: Engine = build_engine(get_settings().database_url)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a request-scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
