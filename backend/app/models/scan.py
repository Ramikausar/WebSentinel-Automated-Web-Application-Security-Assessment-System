"""Scan model (schema foundation created in Phase 1; scan lifecycle arrives in Module 2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, utcnow
from app.models.enums import ScanMode, ScanStatus


class Scan(Base):
    """One authorized scan submitted by a user.

    ``config`` snapshots the effective options so reports/history stay accurate
    even if defaults change later. Counters (``urls_discovered`` /
    ``findings_count``) are maintained by the scan lifecycle from Module 2
    onwards; the dashboard aggregates directly from the child tables instead.
    """

    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    scan_mode: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ScanMode.PASSIVE.value
    )
    authorized: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=ScanStatus.QUEUED.value, index=True
    )
    config: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    max_depth: Mapped[int] = mapped_column(Integer, nullable=False)
    max_urls: Mapped[int] = mapped_column(Integer, nullable=False)
    max_requests: Mapped[int] = mapped_column(Integer, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    urls_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    findings_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    zap_used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, index=True
    )

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<Scan id={self.id} user_id={self.user_id} status={self.status!r}>"
