# WebSentinel — Development Log

> Chronological, append-only record of development.
> **Rules:** never overwrite or delete previous entries. Every implementation task appends a new entry covering what was done, why, which files changed, what was tested, and what comes next.

---

## Entry 001 — 2026-12-19

| Field | Value |
|---|---|
| **Date** | 2026-12-19 |
| **Development phase** | Project initiation (before Phase 1) |
| **Module** | None (repository & documentation baseline) |
| **Task completed** | Reviewed requirements and existing workspace; verified local tooling; initialized Git repository and folder skeleton; created and populated the mandatory documentation set |

### Objective
Establish the project foundation for tracking: an empty Git repository, a clean planned folder structure, and complete initial Markdown documentation describing overview, architecture, database design, API contract, testing strategy, roadmap, and pending status — without writing any application code before approval.

### Pre-check findings
- Workspace directory was empty (0 entries) and not a Git repository.
- Installed tools: Python 3.14.6 (pip 26.1.2), Node.js v24.19.0, npm 11.17.0 (works as `npm.cmd`; `npm.ps1` is blocked because PowerShell execution policy is undefined/restricted), Git 2.55.0.windows.3, Docker 29.6.2.
- Docker CLI installed but Docker daemon is not running (`dockerDesktopLinuxEngine` pipe not found).
- Git identity already configured (`Rami Kausar` / GitHub noreply email).

### Files created
- `.gitignore`
- `README.md`
- `CHANGELOG.md`
- `documentation/PROJECT_DOCUMENTATION.md`
- `documentation/ARCHITECTURE.md`
- `documentation/DEVELOPMENT_LOG.md`
- `documentation/PROJECT_PROGRESS.md`
- `documentation/API_DOCUMENTATION.md`
- `documentation/DATABASE_SCHEMA.md`
- `documentation/TESTING_DOCUMENTATION.md`
- Placeholder markers: `backend/.gitkeep`, `frontend/.gitkeep`, `docker/.gitkeep`, `scripts/.gitkeep`, `docs/screenshots/.gitkeep`

### Files modified
- None (new project)

### Files deleted
- None

### Implementation details
- Ran `git init -b main` (local only). **No commit or push was performed.**
- Created folder skeleton: `backend/`, `frontend/`, `docker/`, `scripts/`, `docs/screenshots/`, `documentation/`.
- Wrote architecture as a modular monolith: React SPA ↔ FastAPI `/api/v1` ↔ SQLAlchemy ↔ SQLite (PostgreSQL-ready); native scan engine with optional OWASP ZAP adapter; in-process thread-pool scan runner.
- Designed planned schema with five tables (`users`, `scans`, `discovered_urls`, `findings`, `scan_events`) and documented enumerations and indexes.
- Documented planned REST API contract (22 endpoints) explicitly marked as not implemented.
- Documented testing strategy and planned test cases; recorded that no tests have been executed.

### Technical decisions made
- **Argon2id via `pwdlib[argon2]`** for password hashing instead of `passlib`, which is unmaintained and has compatibility issues with recent Python/bcrypt releases.
- **PyJWT** for JWT access tokens (Bearer header, 60 min default lifetime, token kept in `localStorage` in the frontend with documented trade-off).
- **In-process `ThreadPoolExecutor`** scan runner with startup recovery for interrupted scans (simplest reliable deployment on a student laptop; replaceable later).
- **SQLite default with portable SQLAlchemy types**; JSON columns for form details, scan config, evidence; Alembic + PostgreSQL verification listed as pending/future.
- **SSRF protection** via centralized `target_guard` and `safe_http`: scheme allowlist, port policy, DNS all-address checks blocking loopback/private/link-local/reserved ranges by default, manual redirect re-validation, explicit `ALLOW_PRIVATE_TARGETS=true` lab opt-in for local Juice Shop/DVWA testing.
- **Passive by default; active opt-in** with authorization confirmation and non-destructive payload policy.
- **Dev ports:** frontend 5173, backend 8000, Juice Shop 3000, DVWA 8081, ZAP API 8080 (avoiding conflict between ZAP and DVWA).

### Bugs encountered
- `npm --version` failed under PowerShell because `npm.ps1` cannot run with the current execution policy. Not a project bug; workaround is `npm.cmd` or setting `RemoteSigned` for CurrentUser. Recorded in docs.

### Tests performed
- No application tests applicable (no executable code yet).
- Verified: workspace listing, `git init` output, tool version commands, Git identity config, creation of directories and documentation files.

### Test results
- Repository initialized successfully on branch `main`.
- Python, Node, Git, Docker CLI versions confirmed; Docker daemon confirmed not running.
- All required Markdown files created.

### Remaining issues
- No application code exists yet.
- No Git commit created yet (intentionally left to the user; awaiting review).
- No Git remote configured.
- Docker Desktop needs to be started before lab target setup (Phase 2+).
- PowerShell npm execution policy needs user decision (use `npm.cmd` or set `RemoteSigned`).

### Next planned task
- On user approval: begin **Phase 1 — Module 1: User Authentication (backend part)**.

---

## Entry 002 — 2026-12-19

| Field | Value |
|---|---|
| **Date** | 2026-12-19 |
| **Development phase** | Project initiation (before Phase 1) |
| **Module** | None (environment verification & documentation correction) |
| **Task completed** | Re-checked Docker availability on user request; verified daemon and existing containers; resolved lab port conflicts in the planned configuration and synchronized documentation |

### Objective
Confirm Docker Desktop is operational and make sure the planned lab ports (Juice Shop, DVWA, ZAP) do not conflict with anything already running on the development machine.

### Findings
- Docker client and server both report **29.6.2**; daemon is running (`Docker Desktop`, `overlayfs` storage driver, 16 CPUs, ~16 GB memory reported).
- `docker compose` version **v5.3.1**.
- Three pre-existing containers are running (not created by this project and **left untouched**):
  - `jenkins-server` — `jenkins/jenkins:lts-jdk21` — host port `8081 → 8080`
  - `wordpress-app` — `wordpress:latest` — host port `8080 → 80`
  - `wordpress-db` — `mariadb:11` — internal `3306` only
- Host port check: `8080` and `8081` in use; `3000`, `8082`, `8090`, `8091`, `8085` free.

### Technical decisions made
- Keep **Juice Shop on `3000`** (free).
- Move **DVWA from `8081` to `8082`** (8081 is occupied by Jenkins).
- Move **ZAP API from `8080` to `8090`** (8080 is occupied by WordPress).
- No containers, images, or volumes were created, started, stopped, or modified during this check.

### Files modified
- `README.md` — Docker prerequisite row, architecture port, config table (`LAB_ALLOWED_PORTS=3000,8082`, `ZAP_API_URL=http://127.0.0.1:8090`), lab testing port note.
- `documentation/ARCHITECTURE.md` — ZAP default URL and `LAB_ALLOWED_PORTS` default; added verified lab port assignments.
- `documentation/PROJECT_DOCUMENTATION.md` — dev tools status (Docker running).
- `documentation/PROJECT_PROGRESS.md` — testing note and environment readiness table.
- `documentation/TESTING_DOCUMENTATION.md` — environment table, container note, port rationale, known-limitations note.
- `CHANGELOG.md` — recorded lab port plan change.

### Files created
- None

### Files deleted
- None

### Bugs encountered
- Planned ZAP port `8080` and DVWA port `8081` conflicted with existing containers. Resolved by moving them to verified-free ports `8090` and `8082` before any compose file was written (no code impact).

### Tests performed
- `docker version --format ...`, `docker info --format ...`, `docker compose version`, `docker ps -a`, `docker images`.
- PowerShell check of listening TCP ports for `3000, 8080, 8081, 8082, 8090, 8091, 8085`.
- Grep across the repository for old port references and Docker status wording; updated all affected documents.

### Test results
- Docker daemon running; Compose available; existing containers healthy (`Up 10 minutes` at check time).
- Ports `3000`, `8082`, `8090` confirmed free.
- No automated application tests applicable (no code yet).

### Remaining issues
- Lab containers for Juice Shop, DVWA, and ZAP are not yet created (planned for Phase 2+).
- Same pending items as Entry 001 (no application code, no commit/push, npm execution policy workaround via `npm.cmd`).

### Next planned task
- On user approval: begin **Phase 1 — Module 1: User Authentication (backend part)**.

---

## Entry 003 — 2026-12-19

| Field | Value |
|---|---|
| **Date** | 2026-12-19 |
| **Development phase** | Phase 1 – Project Foundation |
| **Module** | Module 1 – User Authentication (backend foundation + auth API + frontend auth UI + design system) |
| **Task completed** | Implemented, tested, and documented the complete Module 1 flow: FastAPI backend foundation with SQLite `users` table, Argon2id + JWT authentication endpoints, React/Vite/Tailwind frontend scaffold, enterprise light design system, Login/Register/Overview pages, protected/guest routing, app shell, and logout confirmation |

### Objective
Deliver secure registration, login, session persistence, route protection, and logout end-to-end, with a reusable frontend design system that later modules will use, verified by automated tests and real browser flows.

### Files created

**Backend (`backend/`):**
- `requirements.txt`, `requirements-dev.txt`, `.env.example`, `pytest.ini`
- `app/__init__.py`, `app/main.py`
- `app/core/__init__.py`, `app/core/config.py`, `app/core/database.py`, `app/core/logging_config.py`, `app/core/security.py`
- `app/models/__init__.py`, `app/models/base.py`, `app/models/user.py`
- `app/schemas/__init__.py`, `app/schemas/auth.py`
- `app/services/__init__.py`, `app/services/auth_service.py`
- `app/api/__init__.py`, `app/api/deps.py`, `app/api/v1/__init__.py`, `app/api/v1/auth.py`, `app/api/v1/health.py`
- `tests/__init__.py`, `tests/conftest.py`, `tests/test_auth.py`, `tests/test_health.py`, `tests/test_security.py`
- Local only (gitignored, not committed): `backend/.env` (generated `SECRET_KEY`), `backend/.venv/`, `backend/data/wesentinel.db`

**Frontend (`frontend/`):**
- `package.json`, `package-lock.json`, `vite.config.js`, `index.html`, `public/favicon.svg`
- `src/main.jsx`, `src/App.jsx`, `src/styles/index.css`
- `src/api/client.js`, `src/api/auth.js`
- `src/context/AuthContext.jsx`
- `src/utils/validation.js`
- `src/components/ProtectedRoute.jsx`, `src/components/GuestRoute.jsx`
- `src/components/layout/AuthLayout.jsx`, `src/components/layout/AppShell.jsx`
- `src/components/ui/Alert.jsx`, `Button.jsx`, `Card.jsx`, `ConfirmDialog.jsx`, `FullPageLoader.jsx`, `Input.jsx`, `Logo.jsx`, `PasswordInput.jsx`, `Spinner.jsx`
- `src/pages/LoginPage.jsx`, `src/pages/RegisterPage.jsx`, `src/pages/OverviewPage.jsx`

**Screenshots (`docs/screenshots/`):**
- `01-login.png`, `02-register.png`, `03-overview.png`, `04-logout-confirm.png`

### Files modified
- `README.md`, `CHANGELOG.md`
- `documentation/PROJECT_DOCUMENTATION.md`, `ARCHITECTURE.md`, `API_DOCUMENTATION.md`, `DATABASE_SCHEMA.md`, `TESTING_DOCUMENTATION.md`, `PROJECT_PROGRESS.md`, `DEVELOPMENT_LOG.md` (this entry)

### Files deleted
- Placeholder markers no longer needed: `backend/.gitkeep`, `frontend/.gitkeep`, `docs/screenshots/.gitkeep` (kept `docker/.gitkeep`, `scripts/.gitkeep`)

### Implementation details

**Backend**
- Created Python 3.14 virtualenv in `backend/.venv`; installed pinned runtime and dev dependencies. All packages installed from wheels with no Python 3.14 issues.
- `Settings` (pydantic-settings) loads from env/`.env`: `APP_ENV`, `APP_VERSION`, `API_V1_PREFIX`, `SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `DATABASE_URL`, `CORS_ORIGINS`, plus future keys (`ALLOW_PRIVATE_TARGETS`, `LAB_ALLOWED_PORTS`, `ZAP_ENABLED`, `ZAP_API_URL`, `ZAP_API_KEY`). Production mode rejects the dev secret, `change-me...` placeholders, or secrets shorter than 32 chars.
- SQLAlchemy 2.1 `User` model → `users` table (`id`, `email` unique indexed, `full_name`, `hashed_password`, `is_active`, `created_at`). `Base.metadata.create_all()` runs in FastAPI lifespan; SQLite `data/` directory auto-created.
- Argon2id hashing via `pwdlib[argon2]`; PyJWT HS256 tokens with `sub`, `iat`, `exp`, `type="access"`, `jti`; dummy-hash verification equalizes timing for unknown emails.
- Endpoints: `GET /api/v1/health`, `POST /api/v1/auth/register` (201), `POST /api/v1/auth/login` (200 TokenResponse, 401 generic), `POST /api/v1/auth/logout` (200 acknowledgement, stateless), `GET /api/v1/auth/me` (200 / 401). Consistent error bodies `{"detail": {"code": ..., "message": ...}}`; `WWW-Authenticate: Bearer` on 401; `HTTPBearer(auto_error=False)` for uniform errors.
- Validation: `extra="forbid"` on auth requests; full name 2–120 chars trimmed/collapsed; email normalized lowercase and case-insensitively unique; password 8–128 chars non-blank. `UserRead` excludes password fields and serializes `created_at` as UTC `...Z`.
- Global exception handler returns `{"detail": "Internal server error"}` and logs details server-side; CORS configured from `CORS_ORIGINS`; stdout logging configured.
- Tests use a temporary SQLite DB in the OS temp folder, set env before importing the app, recreate schema per test, and remove the temp dir at session end.

**Frontend**
- Manual Vite 8.4.4 + React 19.3.1 + Tailwind CSS 4.3.5 + React Router 7.18.8 + lucide-react 1.94.0 setup (JavaScript). Dev proxy `/api → http://127.0.0.1:8000`; port 5173 strict.
- Design tokens in `src/styles/index.css` (`--font-sans`, `--color-canvas: #f3f4f6`); enterprise light UI: white cards, slate typography, blue-700 primary buttons, thin slate borders, `rounded-md`, compact forms, no decorative animation/gradients.
- `AuthContext` persists JWT in `localStorage` key `wesentinel.access_token`, restores session via `/auth/me`, clears invalid tokens silently, auto-signs-in after registration, and clears local session on logout even if the API call fails.
- `GuestRoute` redirects signed-in users away from `/login` and `/register`; `ProtectedRoute` redirects unauthenticated visitors to `/login` (remembering the attempted location) and shows a session-check loader while `/auth/me` is in flight. Unknown routes redirect to `/`.
- `AppShell`: sidebar lists only implemented destinations ("Overview"), mobile sidebar toggle + overlay, topbar breadcrumb, user chip with initials, sign-out with `ConfirmDialog` (Escape/backdrop cancel, loading state). `OverviewPage` shows real account data, session-security facts, and an honest empty state for not-yet-implemented modules.
- Login/Register pages: controlled forms, client-side validation mirroring backend rules, focus on first invalid field, server `422` field errors mapped to inputs, `EMAIL_TAKEN` mapped to the email field, loading states on buttons, password visibility toggles, accessible labels/alerts.

### Technical decisions
- **Argon2id via `pwdlib[argon2]`** and **PyJWT** (documented in ARCHITECTURE decisions table).
- **Secure-by-default config:** production refuses weak/placeholder `SECRET_KEY`; development logs a warning when the dev secret is active. Local `.env` uses a generated 64-char URL-safe secret (not displayed or committed).
- **Stateless logout:** `POST /auth/logout` requires a valid token and returns a message; the token stays technically valid until expiry — intentional for this scope and documented as a limitation. Client discards it.
- **`extra="forbid"`** on auth payloads to reject mass-assignment/unknown fields.
- **`httpx2` instead of `httpx`** in `requirements-dev.txt` because Starlette 1.11 deprecates plain `httpx` for `TestClient` (removed the only warning in the test run).
- **Dedicated `GuestRoute`** instead of handling already-authenticated redirects inside each auth page.
- **Test isolation:** env vars set in `tests/conftest.py` before app import; temp SQLite database; schema reset per test.
- **Overview vs Dashboard:** Module 1 lands an account Overview page; the statistics dashboard remains the separate Phase 1 "Dashboard foundation" step because no scan tables exist yet.

### Bugs encountered
1. **Test failure (test bug, not app bug):** `test_development_allows_builtin_dev_secret` expected the built-in dev secret, but `tests/conftest.py` sets `SECRET_KEY` in the environment, so `Settings` picked up the test secret. Fixed the test to pass `secret_key=DEV_SECRET_KEY` explicitly and separately assert the model default. Final suite green.
2. **Starlette deprecation warning:** `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2 instead.` Fixed by installing `httpx2==2.18.1`, removing `httpx`, and updating `requirements-dev.txt`. Final test run has no warnings.
3. **Tooling note (not a product bug):** `npm` via PowerShell still requires `npm.cmd` under the current execution policy.

### Tests performed
- Backend: `.\.venv\Scripts\python.exe -m pytest` (after final changes) → **50 passed in 3.53 s** (33 auth API tests including parametrized validation/token cases, 1 health, 16 security/settings unit tests). First run was 49 passed / 1 failed (bug 1 above).
- Dependency check: `.\.venv\Scripts\python.exe -m pip check` → `No broken requirements found.`
- Frontend: `npm.cmd run build` → **success** (Vite 8.4.4, 2256 modules; JS 288.14 kB / gzip 90.94 kB, CSS 20.39 kB / gzip 4.93 kB).
- Live backend smoke test (Uvicorn on `127.0.0.1:8000`, real dev SQLite): `/health` ok; register 201; login 200 (`bearer`, `expires_in=3600`); `/me` 200; `/me` without token 401.
- OpenAPI check: `GET /openapi.json` → OpenAPI 3.1.0, 5 paths (`/health`, `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`); `GET /docs` → 200.
- Browser verification (desktop Chromium, Vite dev server `http://localhost:5173` proxying `/api`):
  - `/` while signed out → redirected to `/login`.
  - Empty login submit → inline required errors.
  - Register form with invalid email / short password / mismatched confirmation → inline errors.
  - Registered `analyst@example.com` (local dev DB only) → auto sign-in → Overview page with real name/email/member-since.
  - Reload `/` → session restored via `/auth/me`.
  - Sign out dialog → Cancel keeps session; confirm calls logout, clears `localStorage`, redirects to `/login`.
  - Wrong password → red alert "Invalid email or password."
  - Correct login → redirected to Overview.
  - Visiting `/login` while authenticated → redirected to `/`.
  - Invalid token placed in `localStorage` + open `/` → token cleared, redirected to `/login`.
  - Browser console: no errors (only React DevTools info message).
  - Screenshots captured: login, register, overview, logout dialog.

### Test results
- 50/50 backend tests passed; 0 failed; no warnings.
- `pip check` clean; frontend build succeeded; live API smoke test and OpenAPI checks passed.
- 12 desktop UI checks passed; **1 pending:** narrow/mobile viewport browser check (responsive classes are implemented: sidebar hidden/overlay below `lg`, cards stack to one column, but no narrow-viewport browser emulation was available in this step).
- No automated frontend unit tests were added in this module (no test runner configured yet); verification was via production build + real browser flows.

### Remaining issues
- Phase 1 **Dashboard foundation** not started (next step after review).
- Mobile/narrow-width manual UI check pending.
- No commit or push performed (awaiting user review/authorization); no Git remote configured yet.
- Lab Docker containers (Juice Shop, DVWA, ZAP) not created yet (Phase 2+).
- Frontend has no automated test runner yet; may be added in Phase 7 or earlier if needed.
- Dev servers were left running in the background for user inspection (backend `:8000`, frontend `:5173`); local dev DB contains the manual-verification accounts.

### Next planned task
- On user approval of Module 1: complete Phase 1 with the **Dashboard foundation** step (real `/api/v1/dashboard/summary` endpoint + dashboard page with zero-state and empty states), test, update docs, and stop for review. Then begin Phase 2 – Module 2 (Website Crawler & URL Discovery).

---

## Entry 004 — 2026-12-19

| Field | Value |
|---|---|
| **Date** | 2026-12-19 |
| **Development phase** | Phase 1 – Project Foundation (Dashboard foundation step) |
| **Module** | M11 Dashboard — Phase 1 foundation + database schema foundation (`scans`, `discovered_urls`, `findings`, `scan_events`) |
| **Task completed** | Implemented, tested, and documented the real-data dashboard foundation: all four remaining ORM tables, SQLite foreign-key enforcement, user-scoped aggregation endpoint `GET /api/v1/dashboard/summary`, and the `DashboardPage` UI (stat cards, severity distribution, recent scans/findings, empty states, refresh, error/Retry). |

### Objective
Complete Phase 1 with a dashboard that shows **real database values** (never hardcoded numbers): zeros and empty states for a fresh account, accurate aggregates for populated accounts. Because Module 1 had committed the project and pushed it (`8f98a5d`) and the user requested the next step, the dashboard foundation was implemented without touching the committed Module 1 docs (previous Dev Log entries retained verbatim).

### Pre-check findings
- `git log` showed user commit `8f98a5d` ("feat: implement Phase 1 Module 1 user authentication (backend API + frontend UI)") on `main`, tracking `origin/main` (pushed); working tree clean.
- Existing Uvicorn (`:8000`) and Vite (`:5173`) dev servers were still running from Module 1 verification. Both servers were running against the old backend code, so the backend was restarted after implementing the new models/endpoint.
- Local dev DB `backend/data/wesentinel.db` had `users` only; important existing accounts were preserved.

### Files created
**Backend**
- `backend/app/models/enums.py` (`ScanStatus`, `ScanMode`, `PageType`, `Severity`, `Confidence`, `DetectionSource`, `EventLevel`)
- `backend/app/models/scan.py`, `discovered_url.py`, `finding.py`, `scan_event.py`
- `backend/app/schemas/dashboard.py`
- `backend/app/services/dashboard_service.py`
- `backend/app/api/v1/dashboard.py`
- `backend/tests/test_dashboard.py` (13 tests)

**Frontend**
- `frontend/src/api/dashboard.js`
- `frontend/src/components/ui/Badge.jsx`
- `frontend/src/pages/DashboardPage.jsx`

**Screenshots**
- `docs/screenshots/03-dashboard.png` (populated dashboard; temporary verification rows, removed afterwards)
- `docs/screenshots/05-dashboard-empty.png` (real zero-state)

### Files modified
**Backend**
- `backend/app/core/database.py` — SQLite `connect` event listener enabling `PRAGMA foreign_keys=ON`
- `backend/app/models/base.py` — added `utcnow()` helper
- `backend/app/models/__init__.py` — imports/registers all five ORM models and enum classes
- `backend/app/main.py` — registered `dashboard` router under `API_V1_PREFIX`

**Frontend**
- `frontend/src/App.jsx` — index route renders `DashboardPage` instead of `OverviewPage`
- `frontend/src/components/layout/AppShell.jsx` — nav item renamed "Overview" → "Dashboard"
- `frontend/src/components/ui/Card.jsx` — `bodyClassName` now defaults to `px-5 py-4` and replaces (not merges with) the body padding, enabling `p-0` table cards
- `docs/screenshots/04-logout-confirm.png` — recaptured with the "Dashboard" nav label

**Documentation / root files**
- `documentation/DATABASE_SCHEMA.md` (v2: all 5 tables implemented with verified DDL, FK pragma, enums, change log)
- `documentation/API_DOCUMENTATION.md` (6 of 22 endpoints implemented; dashboard contract, definitions, examples, matrix, revision)
- `documentation/TESTING_DOCUMENTATION.md` (63 tests, dashboard automated + 6 browser checks, fixture-bug record, revision)
- `documentation/ARCHITECTURE.md` (implemented file tree/routes/data-flow, decisions 16–19, limitations, revision)
- `documentation/PROJECT_DOCUMENTATION.md` (v0.3: Phase 1 complete awaiting review, module table, stack, DB/API summaries, §10.2 details, screenshots, results)
- `documentation/PROJECT_PROGRESS.md`, `documentation/DEVELOPMENT_LOG.md` (this Entry 004), `CHANGELOG.md`, `README.md`

### Files deleted
- `frontend/src/pages/OverviewPage.jsx` (replaced by `DashboardPage.jsx`)
- `docs/screenshots/03-overview.png` (replaced by dashboard screenshots)

### Implementation details
- Implemented the four remaining planned tables ahead of their modules as the Phase 1 dashboard schema: portable SQLAlchemy types, `UNIQUE(scan_id, normalized_url)` on `discovered_urls`, FKs with `ON DELETE CASCADE` / `SET NULL`, indexes matching the schema document.
- `database.py` enables `PRAGMA foreign_keys=ON` on each new SQLite connection so DB-level cascades actually run (verified by tests).
- `dashboard_service.get_dashboard_summary(db, user_id)` runs SQL aggregates scoped to the user's scans:
  - status counts via `GROUP BY scans.status`;
  - `urls_discovered` counts `discovered_urls` rows joined to the user's scans;
  - active findings by severity (`confidence != 'false_positive'`); `findings_total` is the sum of active severities;
  - latest 5 scans (`created_at DESC, id DESC`) with correlated scalar subqueries for live URL count and active finding count (deliberately not trusting stored counters);
  - latest 5 active findings (`created_at DESC, id DESC`), excluding false positives.
- `DashboardSummary` serializes datetimes as UTC ISO-8601 ending in `Z` (handles naive SQLite datetimes).
- Route `GET /api/v1/dashboard/summary` requires `CurrentUser` (uniform `401 NOT_AUTHENTICATED` + `WWW-Authenticate: Bearer` from existing dependency).
- Frontend `DashboardPage` renders live API data only: six stat cards (total scans/cancelled, in progress = queued + running, completed, failed, URLs discovered, active findings), severity bars with counts and percentages, recent-scans table with status/mode badges and live counts, recent-findings table with severity/confidence/source labels, honest empty states referencing upcoming phases, working Refresh, first-load spinner, error Alert with Retry (retains previously loaded data during failed refresh), AbortController cleanup.
- No new dependencies were added (Python or npm).

### Technical decisions made
- **Implement the 4 remaining tables now as schema foundation** (decision 16) so the dashboard is genuinely database-driven in Phase 1; scanner services for these tables remain Modules 2–9.
- **`StrEnum` constants stored as portable `VARCHAR` strings** (decision 17); no native DB enums or CHECK constraints.
- **SQL aggregates + live correlated counts + false-positive exclusion** (decision 18): dashboard excludes triaged false positives from active metrics; recent-scan counts come from child rows, not possibly stale scan counters.
- **SQLite FK pragma in `build_engine`** (decision 19) to make cascade/set-null behaviour real on SQLite and match PostgreSQL semantics.
- **`DashboardPage` replaces `OverviewPage`** rather than keeping duplicate landing pages; nav label is "Dashboard".
- **Card padding API**: `bodyClassName` replaces the default body padding to avoid Tailwind `p-0` vs `px-5 py-4` ordering conflicts; only dashboard currently passes it.

### Bugs encountered
1. **Test-fixture bug (not an app bug):** first dashboard test run gave 62 passed / 1 failed — `test_discovered_url_is_unique_per_scan_normalized_url` did not raise `IntegrityError` because the helper `make_url` built `http://localhost/same` (no port) while the duplicate used `http://localhost:3000/same`, so they were different URLs. Fixed the helper to derive scheme+netloc from `scan.target_url` via `urlsplit`; test then passed.
2. **Tailwind padding-conflict prevention (design fix before build):** realized `p-0` in `bodyClassName` would not reliably override `px-5 py-4` from `Card`'s default classes, so `Card` was adjusted to let `bodyClassName` replace the default; verified table cards are flush in browser screenshot.

### Tests performed
- Backend: `.\.venv\Scripts\python.exe -m pytest` (backend) → **63 passed, 0 failed** in 13.63 s (50 previous + 13 new in `tests/test_dashboard.py`). First run was 62 passed / 1 failed (bug 1 above); fixed and re-ran green. Zero warnings.
- Dependency check: `.\.venv\Scripts\python.exe -m pip check` → "No broken requirements found."
- Frontend: `npm.cmd run build` → **success** (Vite 8.4.4, 2258 modules, built in 517 ms; `index-*.js` 296.92 kB / gzip 92.98 kB; CSS 22.94 kB / gzip 5.41 kB).
- Live backend: restarted Uvicorn `127.0.0.1:8000`; login analyst → `GET /api/v1/dashboard/summary` → real zero-state (all totals 0, empty lists); unauthenticated → `401`; OpenAPI now lists **6 paths** including `/api/v1/dashboard/summary`. New tables created on startup in the existing dev DB without losing users.
- Browser verification (desktop Chromium, Vite `localhost:5173`):
  - zero-state dashboard for signed-in local account (real zeros, empty-state copy, no console errors/warnings);
  - temporarily seeded 4 scans (queued/running/completed/failed), 9 URLs, 8 findings (7 active + 1 false positive) for that local account via ORM; reloaded `/`; verified stat cards 4 / 2 in progress / 1 completed / 1 failed / 9 URLs / 7 active findings; severity Critical 1·14%, High 3·43%, Medium 1·14%, Low 1·14%, Informational 1·14%; recent scans newest-first with live child counts overriding deliberately wrong stored counters; recent findings = 5 newest active only (false-positive and older active excluded);
  - Refresh button refetched successfully; stopped backend + clicked Refresh → error alert shown with Retry while stats stayed; restarted backend + clicked Retry → alert cleared and data restored;
  - no horizontal overflow at 1296 px (`mainOverflow=0`); no console errors;
  - screenshots saved (`03-dashboard.png`, `05-dashboard-empty.png`, recaptured `04-logout-confirm.png`); deleted temporary verification rows with a cleanup script that refused to touch non-verification scans; DB back to 0 scans/URLs/findings/events; reloaded `/` → zero-state again; sign-out dialog Cancel keeps session.

### Test results
- 63/63 backend tests passed, 0 failed, no warnings; 13 new tests (auth requirement/invalid token, zero-state exact body, totals/severity with false-positive exclusion, per-user isolation, recent-scans limit/order/live counts/Z datetimes, recent-findings limit/order/exclusions, only-false-positives case, five tables created, unique URL constraint per scan, user-delete cascade, URL-delete SET NULL, metadata table set).
- `pip check` clean; frontend build succeeded; live API smoke test passed; 6 OpenAPI paths.
- 6 dashboard browser UI checks passed (UI-DASH-01…06); Module 1's 12 checks remain passed; narrow/mobile viewport check still pending.
- Screenshots: `03-dashboard.png`, `05-dashboard-empty.png` added; `04-logout-confirm.png` updated; `03-overview.png` removed.

### Remaining issues
- Dashboard foundation changes **not committed or pushed** (left to user; no commit/push performed by the agent).
- Phase 1 Dashboard foundation **awaiting user review** before Phase 2 begins.
- No scan creation/population service exists yet (tables are schema foundation only); dashboard will remain in zero-state for real accounts until Module 2+.
- Mobile/narrow-width browser check still pending (no viewport emulation available in the browser tool used).
- Frontend still has no automated unit test runner (manual browser verification + production build only).
- Lab Docker containers (Juice Shop `3000`, DVWA `8082`, ZAP `8090`) not created yet (planned for Phase 2+).
- Dev servers left running for user inspection: backend Uvicorn `:8000` (restarted with dashboard code), frontend Vite `:5173`. Local dev DB holds 2 user accounts, zero scans/URLs/findings/events.

### Next planned task
- On user review/approval of the dashboard foundation (and commit/push): begin **Phase 2 – Module 2: Website Crawler & URL Discovery** — `target_guard`/`safe_http` SSRF protections, `POST/GET /api/v1/scans` + scan runner using the existing `scans`/`discovered_urls`/`scan_events` tables, crawler within depth/URL/request limits, and scan UI. Awaiting user confirmation.

---
