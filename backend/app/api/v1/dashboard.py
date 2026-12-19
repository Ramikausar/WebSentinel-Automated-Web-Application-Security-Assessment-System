"""Dashboard endpoints (Module 11 foundation)."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.dashboard import DashboardSummary
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Dashboard totals, severity distribution, and recent activity for the authenticated user",
)
def read_dashboard_summary(current_user: CurrentUser, db: DbSession) -> DashboardSummary:
    return dashboard_service.get_dashboard_summary(db, current_user.id)
