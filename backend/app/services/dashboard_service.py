"""Dashboard aggregation queries (Module 11 foundation).

Every number returned is computed with SQL aggregates over real rows owned by
the authenticated user. Nothing is hardcoded; a new account naturally gets
zeros and empty lists.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.discovered_url import DiscoveredUrl
from app.models.enums import Confidence, ScanStatus, Severity
from app.models.finding import Finding
from app.models.scan import Scan
from app.schemas.dashboard import (
    DashboardSummary,
    DashboardTotals,
    RecentFinding,
    RecentScan,
    SeverityDistribution,
)

RECENT_SCANS_LIMIT = 5
RECENT_FINDINGS_LIMIT = 5

# Findings triaged as false positives are excluded from active counts and lists.
ACTIVE_FINDING_CONDITION = Finding.confidence != Confidence.FALSE_POSITIVE.value


def _count_scans_by_status(db: Session, user_id: int) -> dict[str, int]:
    rows = db.execute(
        select(Scan.status, func.count())
        .where(Scan.user_id == user_id)
        .group_by(Scan.status)
    ).all()
    return {status: int(count) for status, count in rows}


def _count_discovered_urls(db: Session, user_id: int) -> int:
    stmt = (
        select(func.count())
        .select_from(DiscoveredUrl)
        .join(Scan, DiscoveredUrl.scan_id == Scan.id)
        .where(Scan.user_id == user_id)
    )
    return int(db.scalar(stmt) or 0)


def _count_active_findings_by_severity(db: Session, user_id: int) -> dict[str, int]:
    rows = db.execute(
        select(Finding.severity, func.count())
        .select_from(Finding)
        .join(Scan, Finding.scan_id == Scan.id)
        .where(Scan.user_id == user_id, ACTIVE_FINDING_CONDITION)
        .group_by(Finding.severity)
    ).all()
    return {severity: int(count) for severity, count in rows}


def _recent_scans(db: Session, user_id: int) -> list[RecentScan]:
    # Live child-row counts so the dashboard never depends on a possibly stale counter column.
    url_count = (
        select(func.count(DiscoveredUrl.id))
        .where(DiscoveredUrl.scan_id == Scan.id)
        .correlate(Scan)
        .scalar_subquery()
    )
    active_finding_count = (
        select(func.count(Finding.id))
        .where(Finding.scan_id == Scan.id, ACTIVE_FINDING_CONDITION)
        .correlate(Scan)
        .scalar_subquery()
    )

    stmt = (
        select(
            Scan.id,
            Scan.target_url,
            Scan.hostname,
            Scan.scan_mode,
            Scan.status,
            url_count.label("urls_discovered"),
            active_finding_count.label("findings_count"),
            Scan.created_at,
            Scan.finished_at,
            Scan.duration_seconds,
        )
        .where(Scan.user_id == user_id)
        .order_by(Scan.created_at.desc(), Scan.id.desc())
        .limit(RECENT_SCANS_LIMIT)
    )
    rows = db.execute(stmt).mappings().all()
    return [RecentScan.model_validate(dict(row)) for row in rows]


def _recent_findings(db: Session, user_id: int) -> list[RecentFinding]:
    stmt = (
        select(Finding)
        .join(Scan, Finding.scan_id == Scan.id)
        .where(Scan.user_id == user_id, ACTIVE_FINDING_CONDITION)
        .order_by(Finding.created_at.desc(), Finding.id.desc())
        .limit(RECENT_FINDINGS_LIMIT)
    )
    rows = db.scalars(stmt).all()
    return [RecentFinding.model_validate(row) for row in rows]


def get_dashboard_summary(db: Session, user_id: int) -> DashboardSummary:
    """Build the dashboard summary for one user from real database rows."""
    status_counts = _count_scans_by_status(db, user_id)

    severity_counts = _count_active_findings_by_severity(db, user_id)
    distribution = SeverityDistribution(
        **{severity.value: severity_counts.get(severity.value, 0) for severity in Severity}
    )

    totals = DashboardTotals(
        scans_total=sum(status_counts.values()),
        scans_queued=status_counts.get(ScanStatus.QUEUED.value, 0),
        scans_running=status_counts.get(ScanStatus.RUNNING.value, 0),
        scans_completed=status_counts.get(ScanStatus.COMPLETED.value, 0),
        scans_failed=status_counts.get(ScanStatus.FAILED.value, 0),
        scans_cancelled=status_counts.get(ScanStatus.CANCELLED.value, 0),
        urls_discovered=_count_discovered_urls(db, user_id),
        findings_total=sum(severity_counts.values()),
    )

    return DashboardSummary(
        totals=totals,
        severity_distribution=distribution,
        recent_scans=_recent_scans(db, user_id),
        recent_findings=_recent_findings(db, user_id),
    )
