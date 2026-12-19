"""Tests for the Phase 1 dashboard foundation (DASH-01, DASH-02, schema tables).

The summary endpoint must aggregate real database rows for the authenticated
user only. Tests seed rows directly through the ORM and compare the API
response with the seeded data.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

import pytest
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError

from app.core.database import engine
from app.models import (
    Base,
    Confidence,
    DetectionSource,
    DiscoveredUrl,
    EventLevel,
    Finding,
    Scan,
    ScanEvent,
    ScanMode,
    ScanStatus,
    Severity,
    User,
)

DASHBOARD_URL = "/api/v1/dashboard/summary"
REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
PASSWORD = "A-strong-password-123"
BASE_TIME = datetime(2026, 12, 19, 10, 0, 0, tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def create_account(client, email: str, full_name: str = "Test User") -> tuple[dict, dict[str, str]]:
    """Register + login through the real API and return (user, auth headers)."""
    register_response = client.post(
        REGISTER_URL, json={"full_name": full_name, "email": email, "password": PASSWORD}
    )
    assert register_response.status_code == 201
    login_response = client.post(LOGIN_URL, json={"email": email, "password": PASSWORD})
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return register_response.json(), {"Authorization": f"Bearer {token}"}


def make_scan(
    db_session,
    user_id: int,
    *,
    status: str = ScanStatus.COMPLETED.value,
    created_at: datetime | None = None,
    target_url: str = "http://localhost:3000/",
    hostname: str = "localhost",
    scan_mode: str = ScanMode.PASSIVE.value,
    **overrides,
) -> Scan:
    scan = Scan(
        user_id=user_id,
        target_url=target_url,
        hostname=hostname,
        scan_mode=scan_mode,
        authorized=True,
        status=status,
        config={"max_depth": 2, "max_urls": 50, "max_requests": 300},
        max_depth=2,
        max_urls=50,
        max_requests=300,
        created_at=created_at or BASE_TIME,
        **overrides,
    )
    db_session.add(scan)
    db_session.commit()
    db_session.refresh(scan)
    return scan


def make_url(
    db_session,
    scan: Scan,
    path: str,
    *,
    page_type: str = "general",
    discovered_at: datetime | None = None,
) -> DiscoveredUrl:
    base = "{0.scheme}://{0.netloc}".format(urlsplit(scan.target_url))
    discovered = DiscoveredUrl(
        scan_id=scan.id,
        url=f"{base}{path}",
        normalized_url=f"{base}{path}",
        path=path,
        depth=0,
        http_status=200,
        content_type="text/html",
        page_type=page_type,
        is_internal=True,
        discovered_at=discovered_at or BASE_TIME,
    )
    db_session.add(discovered)
    db_session.commit()
    db_session.refresh(discovered)
    return discovered


def make_finding(
    db_session,
    scan: Scan,
    *,
    rule_id: str = "HDR-001",
    title: str = "Missing security header",
    severity: str = Severity.MEDIUM.value,
    confidence: str = Confidence.CONFIRMED.value,
    detection_source: str = DetectionSource.NATIVE.value,
    affected_url: str = "http://localhost:3000/",
    created_at: datetime | None = None,
    url_id: int | None = None,
    category: str = "Security Misconfiguration",
) -> Finding:
    finding = Finding(
        scan_id=scan.id,
        url_id=url_id,
        rule_id=rule_id,
        title=title,
        affected_url=affected_url,
        category=category,
        severity=severity,
        confidence=confidence,
        description="Test finding description.",
        evidence={"header": "X-Content-Type-Options", "present": False},
        impact="Test impact.",
        remediation="Test remediation.",
        detection_source=detection_source,
        created_at=created_at or BASE_TIME,
    )
    db_session.add(finding)
    db_session.commit()
    db_session.refresh(finding)
    return finding


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------


def test_dashboard_requires_authentication(client):
    response = client.get(DASHBOARD_URL)

    assert response.status_code == 401
    assert response.headers.get("WWW-Authenticate") == "Bearer"
    assert response.json()["detail"]["code"] == "NOT_AUTHENTICATED"


def test_dashboard_rejects_invalid_token(client):
    response = client.get(DASHBOARD_URL, headers={"Authorization": "Bearer not-a-real-token"})

    assert response.status_code == 401


# ---------------------------------------------------------------------------
# DASH-02: zero state for a new account
# ---------------------------------------------------------------------------


def test_dashboard_summary_is_zero_state_for_new_account(client):
    create_account(client, "fresh@example.com")
    _, headers = create_account(client, "fresh2@example.com")

    response = client.get(DASHBOARD_URL, headers=headers)

    assert response.status_code == 200
    assert response.json() == {
        "totals": {
            "scans_total": 0,
            "scans_queued": 0,
            "scans_running": 0,
            "scans_completed": 0,
            "scans_failed": 0,
            "scans_cancelled": 0,
            "urls_discovered": 0,
            "findings_total": 0,
        },
        "severity_distribution": {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "informational": 0,
        },
        "recent_scans": [],
        "recent_findings": [],
    }


# ---------------------------------------------------------------------------
# DASH-01: aggregates match real rows
# ---------------------------------------------------------------------------


def test_dashboard_totals_and_severity_distribution_match_seeded_rows(client, db_session):
    user, headers = create_account(client, "owner@example.com")

    completed_one = make_scan(db_session, user["id"], status="completed", created_at=BASE_TIME)
    completed_two = make_scan(
        db_session, user["id"], status="completed", created_at=BASE_TIME + timedelta(minutes=1)
    )
    make_scan(db_session, user["id"], status="queued", created_at=BASE_TIME + timedelta(minutes=2))
    make_scan(db_session, user["id"], status="running", created_at=BASE_TIME + timedelta(minutes=3))
    make_scan(db_session, user["id"], status="failed", created_at=BASE_TIME + timedelta(minutes=4))
    make_scan(db_session, user["id"], status="cancelled", created_at=BASE_TIME + timedelta(minutes=5))

    # 3 discovered URLs on one completed scan.
    for path in ("/", "/about", "/login"):
        make_url(db_session, completed_one, path)

    # Active findings: critical 1, high 2, medium 1, informational 1; false positives excluded.
    make_finding(db_session, completed_one, severity="critical", title="Critical finding")
    make_finding(db_session, completed_one, severity="high", title="High finding 1", confidence="suspected")
    make_finding(db_session, completed_two, severity="high", title="High finding 2")
    make_finding(db_session, completed_two, severity="medium", title="Medium finding")
    make_finding(db_session, completed_two, severity="informational", title="Info finding")
    make_finding(
        db_session,
        completed_one,
        severity="low",
        title="Triaged noise 1",
        confidence=Confidence.FALSE_POSITIVE.value,
    )
    make_finding(
        db_session,
        completed_two,
        severity="high",
        title="Triaged noise 2",
        confidence=Confidence.FALSE_POSITIVE.value,
    )

    response = client.get(DASHBOARD_URL, headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["totals"] == {
        "scans_total": 6,
        "scans_queued": 1,
        "scans_running": 1,
        "scans_completed": 2,
        "scans_failed": 1,
        "scans_cancelled": 1,
        "urls_discovered": 3,
        "findings_total": 5,
    }
    assert body["severity_distribution"] == {
        "critical": 1,
        "high": 2,
        "medium": 1,
        "low": 0,
        "informational": 1,
    }


def test_dashboard_aggregates_only_the_authenticated_users_data(client, db_session):
    alice, alice_headers = create_account(client, "alice@example.com", "Alice Analyst")
    bob, bob_headers = create_account(client, "bob@example.com", "Bob Tester")

    alice_scan = make_scan(db_session, alice["id"], status="completed", target_url="http://localhost:3000/")
    make_url(db_session, alice_scan, "/")
    make_finding(db_session, alice_scan, severity="high", title="Alice high")

    bob_scan_one = make_scan(db_session, bob["id"], status="completed", target_url="http://localhost:8082/", hostname="localhost")
    bob_scan_two = make_scan(
        db_session, bob["id"], status="failed", created_at=BASE_TIME + timedelta(minutes=1)
    )
    make_url(db_session, bob_scan_one, "/")
    make_url(db_session, bob_scan_one, "/login")
    make_url(db_session, bob_scan_two, "/")
    make_finding(db_session, bob_scan_one, severity="critical", title="Bob critical")
    make_finding(db_session, bob_scan_two, severity="medium", title="Bob medium")

    alice_body = client.get(DASHBOARD_URL, headers=alice_headers).json()
    bob_body = client.get(DASHBOARD_URL, headers=bob_headers).json()
    _, eve_headers = create_account(client, "eve@example.com", "Eve Newcomer")
    eve_body = client.get(DASHBOARD_URL, headers=eve_headers).json()

    assert alice_body["totals"]["scans_total"] == 1
    assert alice_body["totals"]["urls_discovered"] == 1
    assert alice_body["totals"]["findings_total"] == 1
    assert alice_body["severity_distribution"]["high"] == 1
    assert alice_body["severity_distribution"]["critical"] == 0
    assert [scan["target_url"] for scan in alice_body["recent_scans"]] == ["http://localhost:3000/"]
    assert [finding["title"] for finding in alice_body["recent_findings"]] == ["Alice high"]

    assert bob_body["totals"]["scans_total"] == 2
    assert bob_body["totals"]["scans_completed"] == 1
    assert bob_body["totals"]["scans_failed"] == 1
    assert bob_body["totals"]["urls_discovered"] == 3
    assert bob_body["totals"]["findings_total"] == 2
    assert bob_body["severity_distribution"]["critical"] == 1
    assert bob_body["severity_distribution"]["medium"] == 1
    assert bob_body["severity_distribution"]["high"] == 0
    assert {finding["title"] for finding in bob_body["recent_findings"]} == {
        "Bob critical",
        "Bob medium",
    }

    # Another user's data never leaks into a fresh account.
    assert eve_body["totals"]["scans_total"] == 0
    assert eve_body["totals"]["findings_total"] == 0
    assert eve_body["recent_scans"] == []
    assert eve_body["recent_findings"] == []


# ---------------------------------------------------------------------------
# Recent activity: limit, ordering, live child counts, false-positive exclusion
# ---------------------------------------------------------------------------


def test_dashboard_recent_scans_returns_latest_five_with_live_child_counts(client, db_session):
    user, headers = create_account(client, "scans@example.com")

    scans = []
    for index in range(7):
        scan = make_scan(
            db_session,
            user["id"],
            status=ScanStatus.COMPLETED.value if index % 2 == 0 else ScanStatus.FAILED.value,
            created_at=BASE_TIME + timedelta(minutes=index),
            target_url=f"http://localhost:3000/page-{index}",
            hostname="localhost",
            # Deliberately wrong stored counters: the endpoint must use live counts.
            urls_discovered=99,
            findings_count=99,
        )
        scans.append(scan)

    newest = scans[-1]
    db_session.query(Scan).filter(Scan.id == newest.id).update(
        {
            Scan.finished_at: BASE_TIME + timedelta(minutes=10),
            Scan.duration_seconds: 12.5,
            Scan.scan_mode: ScanMode.ACTIVE.value,
        }
    )
    db_session.commit()

    first_url = make_url(db_session, newest, "/")
    make_url(db_session, newest, "/login")
    make_finding(db_session, newest, severity="high", title="Active finding", url_id=first_url.id)
    make_finding(
        db_session,
        newest,
        severity="high",
        title="False positive",
        confidence=Confidence.FALSE_POSITIVE.value,
    )

    response = client.get(DASHBOARD_URL, headers=headers)

    assert response.status_code == 200
    recent = response.json()["recent_scans"]
    assert len(recent) == 5

    # Newest first, newest five only.
    assert [scan["target_url"] for scan in recent] == [
        f"http://localhost:3000/page-{index}" for index in range(6, 1, -1)
    ]

    latest = recent[0]
    assert latest["id"] == newest.id
    assert latest["hostname"] == "localhost"
    assert latest["scan_mode"] == "active"
    assert latest["status"] == "completed"
    assert latest["urls_discovered"] == 2
    assert latest["findings_count"] == 1
    assert latest["duration_seconds"] == 12.5
    assert latest["created_at"].endswith("Z")
    assert latest["finished_at"].endswith("Z")

    oldest_returned = recent[-1]
    assert oldest_returned["finished_at"] is None
    assert oldest_returned["duration_seconds"] is None
    assert oldest_returned["urls_discovered"] == 0
    assert oldest_returned["findings_count"] == 0


def test_dashboard_recent_findings_returns_latest_five_and_excludes_false_positives(client, db_session):
    user, headers = create_account(client, "findings@example.com")
    other_user, _ = create_account(client, "other@example.com")

    scan = make_scan(db_session, user["id"])
    other_scan = make_scan(db_session, other_user["id"])

    for index in range(7):
        make_finding(
            db_session,
            scan,
            rule_id=f"TST-{index:03d}",
            title=f"Finding {index}",
            severity="medium",
            created_at=BASE_TIME + timedelta(minutes=index),
            affected_url=f"http://localhost:3000/finding-{index}",
            detection_source=DetectionSource.COMBINED.value if index == 6 else DetectionSource.NATIVE.value,
        )

    # Newer false positive (same user) and newer active finding (other user) must both be excluded.
    make_finding(
        db_session,
        scan,
        rule_id="FP-001",
        title="Triaged false positive",
        confidence=Confidence.FALSE_POSITIVE.value,
        created_at=BASE_TIME + timedelta(minutes=20),
    )
    make_finding(
        db_session,
        other_scan,
        rule_id="OTH-001",
        title="Other user finding",
        created_at=BASE_TIME + timedelta(minutes=30),
    )

    response = client.get(DASHBOARD_URL, headers=headers)

    assert response.status_code == 200
    recent = response.json()["recent_findings"]
    assert len(recent) == 5
    assert [finding["title"] for finding in recent] == [
        "Finding 6",
        "Finding 5",
        "Finding 4",
        "Finding 3",
        "Finding 2",
    ]
    assert [finding["rule_id"] for finding in recent] == [
        "TST-006",
        "TST-005",
        "TST-004",
        "TST-003",
        "TST-002",
    ]

    newest = recent[0]
    assert newest["scan_id"] == scan.id
    assert newest["category"] == "Security Misconfiguration"
    assert newest["severity"] == "medium"
    assert newest["confidence"] == "confirmed"
    assert newest["detection_source"] == "combined"
    assert newest["affected_url"] == "http://localhost:3000/finding-6"
    assert newest["created_at"].endswith("Z")


def test_dashboard_shows_zero_findings_when_only_false_positives_exist(client, db_session):
    user, headers = create_account(client, "noise@example.com")
    scan = make_scan(db_session, user["id"])
    make_url(db_session, scan, "/")
    make_finding(
        db_session,
        scan,
        severity="critical",
        title="False positive only",
        confidence=Confidence.FALSE_POSITIVE.value,
    )

    body = client.get(DASHBOARD_URL, headers=headers).json()

    assert body["totals"]["scans_total"] == 1
    assert body["totals"]["urls_discovered"] == 1
    assert body["totals"]["findings_total"] == 0
    assert body["severity_distribution"] == {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "informational": 0,
    }
    assert body["recent_findings"] == []
    assert len(body["recent_scans"]) == 1
    assert body["recent_scans"][0]["findings_count"] == 0
    assert body["recent_scans"][0]["urls_discovered"] == 1


# ---------------------------------------------------------------------------
# Schema foundation: tables, constraints, foreign key actions
# ---------------------------------------------------------------------------


def test_schema_creates_all_planned_tables():
    table_names = set(inspect(engine).get_table_names())

    assert {
        "users",
        "scans",
        "discovered_urls",
        "findings",
        "scan_events",
    } <= table_names


def test_discovered_url_is_unique_per_scan_normalized_url(client, db_session):
    user, _ = create_account(client, "unique@example.com")
    scan_one = make_scan(db_session, user["id"])
    scan_two = make_scan(db_session, user["id"], created_at=BASE_TIME + timedelta(minutes=1))

    make_url(db_session, scan_one, "/same")

    # Same normalized URL in another scan is allowed.
    make_url(db_session, scan_two, "/same")

    # Same normalized URL twice in the same scan violates the unique constraint.
    duplicate = DiscoveredUrl(
        scan_id=scan_one.id,
        url="http://localhost:3000/same#fragment",
        normalized_url="http://localhost:3000/same",
        path="/same",
        depth=1,
        page_type="general",
        is_internal=True,
    )
    db_session.add(duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_deleting_user_cascades_to_scans_urls_findings_and_events(client, db_session):
    user, _ = create_account(client, "cascade@example.com")
    scan = make_scan(db_session, user["id"])
    url = make_url(db_session, scan, "/")
    make_finding(db_session, scan, url_id=url.id)
    db_session.add(
        ScanEvent(
            scan_id=scan.id,
            level=EventLevel.INFO.value,
            stage="crawl",
            message="Seeded event for cascade test.",
        )
    )
    db_session.commit()

    stored_user = db_session.get(User, user["id"])
    db_session.delete(stored_user)
    db_session.commit()

    for model in (Scan, DiscoveredUrl, Finding, ScanEvent):
        assert db_session.scalar(select(func.count()).select_from(model)) == 0
    assert db_session.get(User, user["id"]) is None


def test_deleting_discovered_url_sets_finding_url_id_to_null(client, db_session):
    user, _ = create_account(client, "setnull@example.com")
    scan = make_scan(db_session, user["id"])
    url = make_url(db_session, scan, "/page")
    finding = make_finding(db_session, scan, url_id=url.id)

    stored_url = db_session.get(DiscoveredUrl, url.id)
    db_session.delete(stored_url)
    db_session.commit()

    db_session.expire_all()
    kept_finding = db_session.get(Finding, finding.id)
    assert kept_finding is not None
    assert kept_finding.url_id is None


def test_base_metadata_registers_exactly_the_five_tables():
    assert set(Base.metadata.tables) == {
        "users",
        "scans",
        "discovered_urls",
        "findings",
        "scan_events",
    }
