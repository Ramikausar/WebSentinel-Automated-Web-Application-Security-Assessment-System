"""Discovered URL model (schema foundation created in Phase 1; populated by the crawler/analyzers later)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, utcnow
from app.models.enums import PageType


class DiscoveredUrl(Base):
    """A URL found during a scan, with structural metadata about forms and observations.

    Only structural metadata is stored (field names/types, action, method,
    presence of tokens). Password values, CSRF token values, and session
    cookies are never stored here.
    """

    __tablename__ = "discovered_urls"
    __table_args__ = (
        UniqueConstraint("scan_id", "normalized_url", name="uq_discovered_urls_scan_normalized"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scan_id: Mapped[int] = mapped_column(
        ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    normalized_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    path: Mapped[str] = mapped_column(String(2048), nullable=False)
    depth: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
    content_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    page_title: Mapped[str | None] = mapped_column(String(512), nullable=True)
    page_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default=PageType.GENERAL.value, index=True
    )
    detection_method: Mapped[str | None] = mapped_column(String(64), nullable=True)
    form_details: Mapped[list | None] = mapped_column(JSON, nullable=True)
    security_observations: Mapped[list | None] = mapped_column(JSON, nullable=True)
    is_internal: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    discovered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<DiscoveredUrl id={self.id} scan_id={self.scan_id} url={self.url!r}>"
