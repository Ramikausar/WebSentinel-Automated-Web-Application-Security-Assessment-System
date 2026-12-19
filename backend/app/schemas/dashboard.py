"""Dashboard response schemas (Module 11 foundation)."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, field_serializer


def _to_utc_iso(value: datetime | None) -> str | None:
    """Serialize a datetime as UTC ISO-8601 with a ``Z`` suffix (handles naive SQLite values)."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


class DashboardTotals(BaseModel):
    scans_total: int
    scans_queued: int
    scans_running: int
    scans_completed: int
    scans_failed: int
    scans_cancelled: int
    urls_discovered: int
    findings_total: int


class SeverityDistribution(BaseModel):
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    informational: int = 0


class RecentScan(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    target_url: str
    hostname: str
    scan_mode: str
    status: str
    urls_discovered: int
    findings_count: int
    created_at: datetime
    finished_at: datetime | None
    duration_seconds: float | None

    @field_serializer("created_at", "finished_at")
    def _serialize_datetimes(self, value: datetime | None) -> str | None:
        return _to_utc_iso(value)


class RecentFinding(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    scan_id: int
    rule_id: str
    title: str
    affected_url: str
    category: str
    severity: str
    confidence: str
    detection_source: str
    created_at: datetime

    @field_serializer("created_at")
    def _serialize_created_at(self, value: datetime) -> str:
        result = _to_utc_iso(value)
        assert result is not None  # created_at is never NULL
        return result


class DashboardSummary(BaseModel):
    totals: DashboardTotals
    severity_distribution: SeverityDistribution
    recent_scans: list[RecentScan]
    recent_findings: list[RecentFinding]
