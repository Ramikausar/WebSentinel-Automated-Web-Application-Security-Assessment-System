# Changelog

All notable changes to WebSentinel are recorded in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/) once releases begin. Dates use `YYYY-MM-DD`.

---

## [Unreleased]

### Added

**Project initiation (baseline)**
- Initial Git repository structure (`backend/`, `frontend/`, `docker/`, `scripts/`, `docs/screenshots/`, `documentation/`).
- Mandatory documentation baseline: `PROJECT_DOCUMENTATION.md`, `ARCHITECTURE.md`, `API_DOCUMENTATION.md`, `DATABASE_SCHEMA.md`, `TESTING_DOCUMENTATION.md`, `DEVELOPMENT_LOG.md`, `PROJECT_PROGRESS.md`.
- Root `README.md` and `CHANGELOG.md`.
- `.gitignore` covering Python, Node/Vite, environment secrets, local SQLite data, generated reports, IDE, and OS files.
- Planned architecture: modular monolith (React SPA + FastAPI backend + SQLAlchemy + SQLite/PostgreSQL-ready), target guard/SSRF policy, passive-by-default scanning model, optional OWASP ZAP adapter.
- Planned database schema design for `users`, `scans`, `discovered_urls`, `findings`, `scan_events`.
- Planned REST API contract (22 endpoints).

**Phase 1 – Module 1 (User Authentication: backend + frontend)**
- Backend foundation: `pydantic-settings` configuration (`backend/.env.example`, production weak-`SECRET_KEY` guard), SQLAlchemy 2.1 engine/session (`DATABASE_URL`, SQLite directory auto-creation), stdout logging, generic unhandled-exception handler returning `{"detail": "Internal server error"}`, CORS middleware, FastAPI app factory with lifespan table creation.
- `users` table (ORM model `backend/app/models/user.py`): `id`, unique indexed `email`, `full_name`, `hashed_password`, `is_active`, `created_at`.
- Authentication service and API:
  - `POST /api/v1/auth/register` (201; Argon2id via `pwdlib[argon2]`; case-insensitive email uniqueness; 409 `EMAIL_TAKEN`).
  - `POST /api/v1/auth/login` (200 TokenResponse; PyJWT HS256, 60-minute default lifetime; generic 401 `INVALID_CREDENTIALS`; dummy-hash timing mitigation for unknown emails).
  - `POST /api/v1/auth/logout` (200 acknowledgement; stateless JWT — client discards the token).
  - `GET /api/v1/auth/me` (current user; 401 `NOT_AUTHENTICATED` with `WWW-Authenticate: Bearer` on any token/account failure).
  - `GET /api/v1/health`.
- Backend test suite (`pytest` 9.2.0): 50 tests — AUTH-01…AUTH-10, FND-01/FND-02, plus password-hash, JWT, and settings unit tests; isolated temporary SQLite database per test session.
- Frontend scaffold: React 19 + Vite 8 + Tailwind CSS 4 (`@tailwindcss/vite`) + React Router 7 + lucide-react (JavaScript); dev server on `:5173` proxying `/api` to `http://127.0.0.1:8000`.
- Enterprise light design system: theme tokens (`src/styles/index.css`) and reusable primitives (`Button`, `Input`, `PasswordInput`, `Alert`, `Card`, `ConfirmDialog`, `Spinner`, `FullPageLoader`, `Logo`).
- Authentication UI:
  - `LoginPage` and `RegisterPage` with client-side validation mirroring backend rules, inline field errors, server error mapping (`422` field errors, `EMAIL_TAKEN`), password show/hide toggle, loading states.
  - `AuthContext` (token in `localStorage` key `wesentinel.access_token`, session restore via `/auth/me`, auto sign-in after registration, logout clearing the local session even if the API call fails).
  - `ProtectedRoute` (redirects unauthenticated users to `/login`, remembering the attempted location) and `GuestRoute` (redirects signed-in users away from auth pages).
  - `AuthLayout`, `AppShell` (sidebar with implemented destinations only, responsive mobile toggle/overlay, topbar breadcrumb, user chip, sign-out with confirmation dialog), and `OverviewPage` showing real account data and an honest "no assessment modules available yet" empty state.
  - `src/api/client.js` fetch wrapper with `ApiError` normalization; `src/api/auth.js` endpoint helpers.
- Screenshots captured in `docs/screenshots/`: `01-login.png`, `02-register.png`, `03-overview.png`, `04-logout-confirm.png`.

**Phase 1 – Dashboard foundation & database schema foundation**
- Database schema foundation (SQLAlchemy 2.1 ORM models): implemented the four remaining planned tables alongside `users` — `scans` (`backend/app/models/scan.py`), `discovered_urls` with `UNIQUE(scan_id, normalized_url)` (`discovered_url.py`), `findings` (`finding.py`), `scan_events` (`scan_event.py`); enums centralized in `backend/app/models/enums.py` (`ScanStatus`, `ScanMode`, `PageType`, `Severity`, `Confidence`, `DetectionSource`, `EventLevel`); shared `utcnow()` helper in `models/base.py`; all models registered in `models/__init__.py`.
- SQLite foreign-key enforcement: `build_engine()` registers a `connect` listener running `PRAGMA foreign_keys=ON`, so `ON DELETE CASCADE` / `ON DELETE SET NULL` actions are enforced (verified by cascade and set-null tests).
- Dashboard API: `GET /api/v1/dashboard/summary` (Bearer-protected) with `backend/app/services/dashboard_service.py` and `backend/app/schemas/dashboard.py` — user-scoped SQL aggregates only: scan status counts, discovered-URL count, active findings by severity (`confidence != 'false_positive'`), live child-row counts for the latest 5 scans (correlated subqueries, not stored counters), and latest 5 active findings; UTC ISO-8601 `Z` datetimes; real zero-state for fresh accounts. `backend/app/api/v1/dashboard.py` registered in `main.py` (6 OpenAPI paths total).
- Dashboard UI: `frontend/src/pages/DashboardPage.jsx` replacing `OverviewPage.jsx` as the `/` landing; six stat cards (Total scans/cancelled, In progress, Completed, Failed, URLs discovered, Active findings), severity distribution bars with counts/percentages, Recent scans and Recent findings tables with semantic badges, honest empty states, working Refresh (`AbortController` cleanup), first-load spinner, and error Alert with Retry that retains previously loaded data on failed refresh. Added `frontend/src/api/dashboard.js` and `frontend/src/components/ui/Badge.jsx`; `AppShell` nav renamed "Overview" → "Dashboard"; `Card` body padding overridable via `bodyClassName`.
- Tests: 13 new backend tests in `backend/tests/test_dashboard.py` (auth/401, exact zero-state, totals and severity with false-positive exclusion, per-user isolation, recent-list limits/ordering/live counts/Z datetimes, only-false-positives case, all five tables created, unique URL per scan, user-delete cascade, URL-delete SET NULL, metadata table set) → total **63 passed**.
- Screenshots: `docs/screenshots/03-dashboard.png` (populated with real API aggregates while temporary verification rows existed, removed afterwards), `docs/screenshots/05-dashboard-empty.png` (real zero-state), recaptured `docs/screenshots/04-logout-confirm.png` with Dashboard nav label.

### Changed
- Planned lab ports updated after Docker verification: DVWA `8081 → 8082`, OWASP ZAP API `8080 → 8090` (Juice Shop remains `3000`), because host ports `8080`/`8081` are occupied by existing unrelated containers. `LAB_ALLOWED_PORTS` default now `3000,8082`. Docker daemon confirmed running.
- `backend/requirements-dev.txt` uses `httpx2==2.18.1` instead of `httpx` (Starlette's `TestClient` recommends `httpx2`; plain `httpx` is deprecated for this purpose).
- API, database, testing, architecture, project, progress, README, and changelog documentation updated to reflect implemented Module 1 (5 of 22 endpoints implemented; `users` table implemented; others planned).
- Dashboard foundation: `/api/v1/dashboard/summary` now implemented (6 of 22 endpoints); all five schema tables implemented; `DashboardPage` replaces `OverviewPage` as the authenticated landing and the sidebar destination is renamed "Dashboard"; `Card`'s `bodyClassName` replaces the default `px-5 py-4` padding to support full-bleed table cards.
- Module 1 committed and pushed by the user as `8f98a5d`; dashboard-foundation changes remain uncommitted pending user review.

### Fixed
- Corrected `test_development_allows_builtin_dev_secret`: the test environment sets `SECRET_KEY`, which overrode the built-in default; the test now passes the dev secret explicitly and asserts the model default separately.
- Removed the only pytest deprecation warning (Starlette `TestClient` with `httpx`) by switching to `httpx2`.
- Dashboard test fixture bug: `make_url` in `tests/test_dashboard.py` built URLs without the target port so the duplicate-URL constraint test used two different URLs; the helper now derives scheme + netloc from the scan's `target_url` and the uniqueness test passes.

### Removed
- Placeholder `.gitkeep` files in `backend/`, `frontend/`, and `docs/screenshots/` now that real files exist there (`docker/.gitkeep` and `scripts/.gitkeep` remain).
- `frontend/src/pages/OverviewPage.jsx` replaced by `DashboardPage.jsx`; `docs/screenshots/03-overview.png` replaced by dashboard screenshots.

### Security
- Documented security architecture: Argon2id password hashing, JWT bearer tokens, SSRF protections, authorization confirmation for active scans, non-destructive payload policy, evidence hygiene, secrets in `.env` only.
- Implemented auth hardening: production refuses the built-in development secret, `change-me...` placeholders, or `SECRET_KEY` shorter than 32 characters; `extra="forbid"` on auth request bodies rejects unknown/mass-assignment fields; generic login failures with dummy Argon2id verification for unknown emails; unique Argon2id salts; password fields/hashes never returned by the API; protected routes re-check that the user exists and is active; JWT expiry enforced; `WWW-Authenticate: Bearer` on 401s; local `.env` secrets gitignored.

### Documentation
- Created all required Markdown documentation files with initial project overview, roadmap, architecture plan, and pending task status.
- Phase 1 – Module 1 documentation sync: `PROJECT_DOCUMENTATION.md` v0.2 (implementation details, screenshot inventory, results), `ARCHITECTURE.md` (implemented file tree, auth behaviour, config table, decisions 11–15), `API_DOCUMENTATION.md` (5 endpoints implemented with actual contracts), `DATABASE_SCHEMA.md` (verified `users` DDL), `TESTING_DOCUMENTATION.md` (executed tests and UI verification), `DEVELOPMENT_LOG.md` Entry 003, `PROJECT_PROGRESS.md`, `README.md`.
- Phase 1 – Dashboard foundation documentation sync: `PROJECT_DOCUMENTATION.md` v0.3, `ARCHITECTURE.md` (models, routes, dashboard data flow, decisions 16–19), `API_DOCUMENTATION.md` (6 of 22 endpoints, dashboard definitions and examples), `DATABASE_SCHEMA.md` v2 (all five tables with verified DDL, FK pragma, enums), `TESTING_DOCUMENTATION.md` (63 tests, dashboard UI checks, failure record), `DEVELOPMENT_LOG.md` Entry 004, `PROJECT_PROGRESS.md`, `README.md`.

---

## Version History

| Version | Date | Summary |
|---|---|---|
| (unreleased) | 2026-12-19 | Project initiation and documentation baseline. |
| (unreleased) | 2026-12-19 | Phase 1 – Module 1: User Authentication implemented (backend API + React frontend + tests + design system); committed and pushed by user as `8f98a5d`. |
| (unreleased) | 2026-12-19 | Phase 1 – Dashboard foundation: four remaining schema tables, `/api/v1/dashboard/summary`, `DashboardPage`, 63 backend tests passing; awaiting user review (uncommitted). |
