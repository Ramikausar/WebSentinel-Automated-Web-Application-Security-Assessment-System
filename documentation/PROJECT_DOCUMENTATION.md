# WebSentinel — Project Documentation

**Project:** WebSentinel – Automated Web Application Vulnerability Scanner
**Programme:** Master of Computer Applications (MCA) — Intermediate Project
**Planned development window:** January – April 2027 (repository initialized 19 December 2026)
**Development environment:** Windows laptop, local Docker lab targets
**Document version:** 0.3 (Phase 1 foundation complete — Module 1 committed by user; Dashboard foundation implemented, awaiting review)
**Last updated:** 2026-12-19

---

## 1. Project Overview

WebSentinel is a **web-based automated web application vulnerability scanner** for authorized security assessments. A user registers, logs in, submits a website they own or have permission to test, and WebSentinel:

1. validates the target safely (SSRF-aware),
2. crawls the site within strict limits and stores discovered URLs/pages/forms,
3. discovers login, registration, password-reset, and account pages using **content and form analysis** (not just URL keywords),
4. analyzes HTTP security headers, SSL/TLS configuration, cookie security, HTTP methods, and commonly exposed sensitive files/directories,
5. performs safe vulnerability checks (SQL injection indicators, XSS indicators, misconfigurations, information disclosure) in passive mode by default and limited active mode only after explicit authorization,
6. optionally integrates **OWASP ZAP** through its REST API for additional alerts while remaining fully functional without ZAP,
7. classifies every finding with severity, confidence, evidence, impact, and remediation guidance,
8. presents everything on a real-data dashboard with scan history and comparison, and
9. generates downloadable **HTML** and **PDF (ReportLab)** reports.

---

## 2. Problem Statement

Small organizations, student developers, and early-stage startups often deploy web applications without a routine security review. Commercial scanners are expensive and manual penetration testing requires specialist time. Existing free tools are powerful but often produce raw, hard-to-interpret output and are not organized around a trackable assessment workflow.

WebSentinel addresses this by providing a centralized, self-hosted assessment platform that:

- automates **discovery** (crawling, login portals, sensitive paths),
- automates **configuration review** (headers, TLS, cookies),
- performs **conservative, evidence-based vulnerability checks** that do not damage targets,
- explains **what was found, how confident we are, and how to fix it**, and
- keeps **history and reports** so remediation progress can be tracked.

The project is also an educational vehicle for learning web security fundamentals, secure API design, and full-stack software engineering.

---

## 3. Objectives

| # | Objective | Measure of success |
|---|---|---|
| O1 | Provide secure user authentication and protected application routes | Register/login/logout works; protected endpoints reject unauthenticated requests; passwords stored only as Argon2id hashes |
| O2 | Crawl an authorized website and store unique discovered URLs | URLs, titles, status codes stored with deduplication, depth/URL/request limits respected |
| O3 | Discover authentication-related pages accurately | Login/register/password-reset/account pages identified via form structure and content signals, with security observations |
| O4 | Analyze HTTP security configurations | Header, TLS, cookie, directory/sensitive-file modules produce explained findings with remediation |
| O5 | Detect common web vulnerability indicators safely | Non-destructive passive/active checks with clear confidence labels and sanitized evidence |
| O6 | Integrate OWASP ZAP without creating a dependency | ZAP status visible; alerts normalized when available; scans complete natively when ZAP is unavailable |
| O7 | Classify risk consistently | Every finding carries rule ID, category, severity, confidence, impact, remediation, source, timestamp |
| O8 | Present real scan data in a usable interface | Enterprise-style React UI backed only by real database queries; dashboard, history, comparison, filtering |
| O9 | Generate professional reports | HTML and PDF reports including methodology, findings, evidence, remediation, limitations |
| O10 | Maintain honest documentation and tests | Documentation synchronized with code; executed test results recorded; incomplete work marked incomplete |

---

## 4. Scope

### In scope
- Single-user-owned multi-user web application (each user sees only their own scans).
- Target validation and SSRF safeguards; passive default; opt-in limited active checks.
- Crawling, login/registration/reset discovery, header/TLS/cookie/sensitive-path analysis, safe vulnerability indicator checks.
- Optional OWASP ZAP REST integration.
- Dashboard, scan history, scan comparison, findings triage (false positive marking), HTML/PDF reports.
- Controlled lab testing against OWASP Juice Shop and DVWA (and ZAP when available).

### Out of scope (for this project)
- Authenticated crawling behind third-party login systems or brute-force credential testing.
- Destructive exploitation, data exfiltration, or payloads that modify target data.
- Distributed scanning infrastructure, multi-tenant organizations, RBAC beyond scan ownership.
- Continuous/scheduled scanning and CI/CD integrations.
- Mobile app security, network/infrastructure port scanning, or source-code review.
- Full CVSS scoring (severity is a documented rule-based rubric; no invented CVSS values).

---

## 5. Technology Stack

| Layer | Technology | Status |
|---|---|---|
| Backend language | Python 3 (installed: 3.14.6) | Verified installed |
| Backend framework | FastAPI + Uvicorn | Installed & implemented (Module 1) |
| Validation | Pydantic (v2) + pydantic-settings | Installed & implemented (Module 1) |
| ORM | SQLAlchemy 2.0 (2.1.10) | Installed & implemented (Module 1 `users`; Dashboard foundation schema for `scans`, `discovered_urls`, `findings`, `scan_events`) |
| Auth | PyJWT + pwdlib[argon2] (Argon2id) | Installed & implemented (Module 1) |
| HTTP client / parsing | requests + BeautifulSoup4 + lxml | Planned (Phase 2) |
| TLS/socket analysis | Python `ssl`, `socket` | Planned (Phase 4) |
| Hashing / metadata | `hashlib` where required (e.g., stable fingerprints) | Planned (as required) |
| PDF generation | ReportLab | Planned (Phase 6) |
| Database | SQLite by default; PostgreSQL-ready schema | All 5 schema tables implemented; services populating the 4 scan tables arrive in Modules 2–9 |
| Frontend | React 19 (JavaScript) + Vite 8 + Tailwind CSS 4 + React Router 7 + lucide-react | Installed & implemented (Module 1 auth UI, app shell, design system; Dashboard foundation page) |
| Tests | pytest 9.2 + FastAPI TestClient via httpx2 | Implemented (63 backend tests) |
| External scanner (optional) | OWASP ZAP REST API | Planned (Phase 5) |
| Lab targets | OWASP Juice Shop, DVWA (Docker) | Planned (Phase 2+) |
| Dev tools | VS Code, Git, GitHub, Docker Desktop, Windows PowerShell | Git/Node/Python verified; Docker daemon verified running on 2026-12-19 |

---

## 6. System Architecture Summary

WebSentinel is a modular monolith:

- **React SPA** (Vite dev server, port 5173) communicates with the backend only through `/api/v1` JSON endpoints and a Vite `/api` proxy.
- **FastAPI backend** (Uvicorn, port 8000) is organized into `api` → `services` → `scanner`/`reports`/`risk` → `models` layers.
- **Scan execution** uses an in-process `ThreadPoolExecutor` worker; progress and counts are written to the database and polled by the UI.
- **All target requests** pass through `target_guard` (URL/DNS/SSRF validation) and `safe_http` (manual redirect re-validation, timeouts, size limits, rate limiting).
- **SQLite** stores users, scans, discovered URLs, findings, and scan events through SQLAlchemy 2.0 models with portable types for PostgreSQL readiness.
- **ZAP** is an optional adapter that normalizes ZAP alerts into the same `findings` table.

Full details and diagrams: [`ARCHITECTURE.md`](./ARCHITECTURE.md).

---

## 7. Module Descriptions and Status

> Legend: **Not started** · **In progress** · **Implemented – awaiting review** · **Verified complete**

| Module | Description | Key outputs | Status |
|---|---|---|---|
| M1 User Authentication | Registration, login, Argon2id password hashing, JWT bearer auth, protected frontend/backend routes, logout | Implemented: `users` table, `/api/v1/auth/*` + `/health`, `AuthContext`, `ProtectedRoute`/`GuestRoute`, Login/Register pages, app shell, initial design system, `docs/screenshots/01–02` | **Verified complete** — reviewed and committed/pushed by user as `8f98a5d` (50 tests passed at that time; 12 desktop UI checks passed; mobile-width check still pending) |
| M2 Website Crawler & URL Discovery | Target validation, BFS crawl within depth/URL/request limits, internal link extraction, titles/status codes, deduplication, redirect/timeout/error handling | `scans`, `discovered_urls`, crawler service, scan UI | Not started |
| M3 Login Page Detection & Discovery | Probe common auth paths; analyze HTML forms and content signals for login, registration, forgot-password, reset, account, auth endpoints; security observations (HTTPS usage, CSRF indicators, insecure form submission, cookie attributes, headers) | `page_type`, `detection_method`, `form_details`, `security_observations`, results UI | Not started |
| M4 HTTP Security Header Analyzer | CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy: missing/weak/misconfigured with explanation and recommendation | Header findings | Not started |
| M5 SSL/TLS Analyzer | HTTPS availability, certificate validity/expiry/hostname match/issuer, safely measurable protocol/cipher info, HTTP→HTTPS redirect | TLS findings | Not started |
| M6 Cookie & Session Security Analyzer | HttpOnly, Secure, SameSite, expiry, domain, path for cookies set by target | Cookie findings | Not started |
| M7 Directory & Sensitive File Discovery | Controlled existence checks for `robots.txt`, `sitemap.xml`, directory listing, exposed config/backup files, sensitive resources; no unnecessary content download/storage | Exposure findings | Not started |
| M8 Common Vulnerability Detection | Safe passive/active checks: SQLi indicators, XSS indicators, security misconfigurations, information disclosure, insecure HTTP methods, directory listing, exposed resources, insecure forms | Normalized findings with confidence | Not started |
| M9 OWASP ZAP Integration | ZAP API client, status check, scan trigger/spider/passive scan, alert retrieval, mapping to URLs and findings, merge/dedupe with native findings | ZAP findings (`detection_source="zap"`), ZAP status panel | Not started |
| M10 Risk Assessment & Remediation | Deterministic rule catalog: severity rubric, confidence definitions, category mapping, impact and remediation text, evidence standards | `risk/taxonomy.py`, `risk/remediation.py` | Not started |
| M11 Dashboard | Real DB aggregates: total/completed/failed scans, URLs discovered, findings totals, severity distribution, recent scans, recent findings, scan status | Dashboard page + `/dashboard/summary` | **Foundation implemented – awaiting review** (Phase 1): all 5 tables, `/api/v1/dashboard/summary` user-scoped SQL aggregates, `DashboardPage` stat cards, severity distribution, recent scans/findings, empty states; 6 dashboard tests + 6 browser checks passed; full dashboard enhancements remain in Phase 6 |
| M12 Scan History & Comparison | History list, filters, scan detail, duration, finding summary, comparison between two scans (new/resolved/persisting) | History & compare pages/endpoints | Not started |
| M13 Report Generation | HTML and ReportLab PDF reports with target, scan metadata, config, summary, severity distribution, findings, evidence, remediation, limitations and methodology | Report endpoints, download UI | Not started |

---

## 8. Database Design Summary

**Implemented:** all five tables — `users` (Module 1) and `scans`, `discovered_urls`, `findings`, `scan_events` (added as the Phase 1 dashboard-foundation schema so the dashboard aggregates real rows; created automatically on startup). Verified DDL for every table is in `DATABASE_SCHEMA.md`. The services that populate the four scan-related tables arrive in Modules 2–9.

Highlights:

- `discovered_urls` has `UNIQUE(scan_id, normalized_url)` to guarantee no duplicate URLs per scan (verified by test).
- `findings` carries everything required by Module 10 (rule ID, title, URL, category, severity, confidence, description, evidence JSON, impact, remediation, detection source, timestamp); `false_positive` findings stay stored but are excluded from active dashboard metrics.
- `scans.config` JSON snapshots the options used so reports/history remain accurate.
- `scan_events` provides progress/stage history without log parsing.
- Foreign keys are enforced on SQLite (`PRAGMA foreign_keys=ON` per connection): deleting a user cascades to scans; deleting a scan cascades to URLs, findings, and events; deleting a URL sets `findings.url_id` to `NULL` (verified by tests).
- Enumerated values are centralized as Python `StrEnum` classes in `backend/app/models/enums.py` and stored as short strings for SQLite/PostgreSQL portability.

Full column-level schema: [`DATABASE_SCHEMA.md`](./DATABASE_SCHEMA.md).

---

## 9. API Summary

REST JSON API under `/api/v1`: health, auth (4 endpoints), scans (10), dashboard (1), findings (3), reports (1), ZAP (2) — 22 endpoints planned in total. **Implemented and verified: 6 endpoints** — `GET /api/v1/health`, `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`, and `GET /api/v1/dashboard/summary`. All protected endpoints require a Bearer token; the dashboard summary aggregates only the signed-in user's real rows. Full contracts and status matrix: [`API_DOCUMENTATION.md`](./API_DOCUMENTATION.md).

---

## 10. Implementation Details

### 10.1 Phase 1 – Module 1: User Authentication (implemented 2026-12-19)

**Backend (FastAPI, `backend/app/`):**

- `core/config.py` — `Settings` (pydantic-settings) loaded from environment / `.env`. Refuses to start in production with the built-in development secret, a `change-me...` placeholder, or a secret shorter than 32 characters. CORS origins parsed from a comma-separated string.
- `core/database.py` — SQLAlchemy 2.1 engine and `SessionLocal`, `get_db()` request dependency; creates the SQLite `data/` directory automatically; portable engine options for PostgreSQL.
- `core/security.py` — Argon2id hashing/verification via `pwdlib`; `create_access_token` / `decode_access_token` using PyJWT HS256 with required claims `exp`, `iat`, `sub`, `type`; a pre-computed dummy hash equalizes timing for unknown emails.
- `models/base.py`, `models/user.py` — `User` ORM model → `users` table.
- `schemas/auth.py` — `RegisterRequest` (name 2–120 chars trimmed/collapsed, valid email normalized to lower case, password 8–128 chars non-blank, extra fields forbidden), `LoginRequest`, `UserRead` (never exposes password fields; serializes `created_at` as UTC ISO-8601 `Z`), `TokenResponse`, `MessageResponse`. Password rules live as constants here and are mirrored in `frontend/src/utils/validation.js`.
- `services/auth_service.py` — `register_user` (duplicate check + `IntegrityError` fallback for races), `authenticate_user` (generic failure for unknown email, wrong password, inactive account).
- `api/deps.py` — `HTTPBearer(auto_error=False)` + `get_current_user`; every token failure returns the same `401 NOT_AUTHENTICATED` JSON with `WWW-Authenticate: Bearer`.
- `api/v1/auth.py` — `POST /register` (201), `POST /login` (200 + token), `POST /logout` (200 acknowledgement, stateless), `GET /me`. `api/v1/health.py` — `GET /health`.
- `main.py` — `create_app()` factory, CORS middleware, router registration under `API_V1_PREFIX`, lifespan creates tables and logs startup, generic `Exception` handler returns `{"detail": "Internal server error"}` without leaking details, development-secret warning.
- Logging: `core/logging_config.py` outputs timestamped lines to stdout. User IDs may be logged on register/login; passwords and tokens are never logged.

**Frontend (React + Vite + Tailwind CSS, `frontend/src/`):**

- `api/client.js` — fetch wrapper with `ApiError` (status, domain `code`, `fieldErrors` mapped from FastAPI `422` arrays, friendly network/5xx messages).
- `api/auth.js` — register/login/logout/me helpers.
- `context/AuthContext.jsx` — token in `localStorage` key `wesentinel.access_token`; on startup calls `/auth/me` to restore the session (clears token on failure); `login`, `register` (registers then signs in automatically), `logout` (calls endpoint, clears token even if the call fails).
- `components/ProtectedRoute.jsx` / `GuestRoute.jsx` — redirect unauthenticated users to `/login` (remembering the attempted location) and signed-in users away from `/login` and `/register`; full-page loader while the session is being verified.
- `components/layout/AuthLayout.jsx` — branded header, card layout, authorization reminder. `components/layout/AppShell.jsx` — sidebar (only implemented destinations), mobile sidebar toggle/overlay, topbar breadcrumb, user chip, sign-out with `ConfirmDialog`.
- `components/ui/` — reusable design-system primitives: `Button`, `Input`, `PasswordInput` (show/hide toggle), `Alert`, `Card`, `ConfirmDialog`, `Spinner`, `FullPageLoader`, `Logo` (extended with `Badge` in the dashboard foundation), plus Tailwind v4 theme tokens in `styles/index.css`.
- `pages/LoginPage.jsx`, `pages/RegisterPage.jsx` — client validation with focus management, inline field errors, server field-error mapping (`EMAIL_TAKEN` → email field), loading states, password visibility toggles.
- `pages/OverviewPage.jsx` — Module 1 authenticated landing showing real account data, session-security facts, and an honest "no assessment modules available yet" empty state. It was **replaced by `DashboardPage.jsx`** in the dashboard foundation and removed.
- Design system: white surfaces, `#f3f4f6` canvas, slate typography, blue-700 primary actions, thin slate borders, 6 px (`rounded-md`) radii, compact tables/forms, lucide icons used only where they carry meaning, no gradients/glassmorphism/decorative animation.

**Known deviations / notes:** `_DUMMY_HASH` is computed once at import using Argon2id parameters; the logout endpoint does not revoke tokens (stateless JWT); the Module 1 authenticated landing was an account Overview while no database tables for scans existed — it has since been replaced by the real-data dashboard.

---

### 10.2 Phase 1 – Dashboard Foundation (implemented 2026-12-19; awaiting review)

**Backend — schema and data layer (new/modified files)**

- `models/enums.py` — `StrEnum` classes holding all stored string values: `ScanStatus`, `ScanMode`, `PageType`, `Severity`, `Confidence`, `DetectionSource`, `EventLevel`.
- `models/base.py` — added shared `utcnow()` helper returning timezone-aware UTC datetimes.
- `models/scan.py`, `models/discovered_url.py`, `models/finding.py`, `models/scan_event.py` — typed SQLAlchemy models for the four remaining planned tables: all columns, defaults, indexes, `UNIQUE(scan_id, normalized_url)` on `discovered_urls`, and foreign keys with `ON DELETE CASCADE` / `ON DELETE SET NULL`. `models/__init__.py` imports every model so `Base.metadata` registers all five tables.
- `core/database.py` — `build_engine()` now registers a SQLAlchemy `connect` event listener that executes `PRAGMA foreign_keys=ON` on every SQLite connection, so the declared cascade / set-null actions are enforced just as they would be in PostgreSQL.
- `schemas/dashboard.py` — `DashboardTotals`, `SeverityDistribution` (five keys defaulting to 0), `RecentScan`, `RecentFinding`, `DashboardSummary`. Datetimes are serialized as UTC ISO-8601 with `Z` (naive SQLite values are normalized to UTC). `RecentScan`/`RecentFinding` support `from_attributes`.
- `services/dashboard_service.py` — all numbers are real, user-scoped SQL aggregates:
  - status counts with `SELECT status, COUNT(*) ... GROUP BY status` filtered by `scans.user_id`;
  - `urls_discovered` = count of `discovered_urls` joined to the user's scans;
  - active findings grouped by severity (`confidence != 'false_positive'`), joined to the user's scans; `findings_total` = sum of those counts;
  - `recent_scans`: latest 5 ordered by `created_at DESC, id DESC`; per-scan `urls_discovered` and `findings_count` are computed with correlated scalar count subqueries (live child rows, active findings only) so stored counter columns can never distort the dashboard;
  - `recent_findings`: latest 5 active findings ordered by `created_at DESC, id DESC`, excluding `false_positive`.
- `api/v1/dashboard.py` — `GET /api/v1/dashboard/summary` protected by `CurrentUser`, returning `DashboardSummary`; registered in `main.py`. OpenAPI now lists **6 paths**.

**Frontend (new/modified files)**

- `api/dashboard.js` — `dashboardApi.summary(token, signal)` using the existing `apiRequest` wrapper.
- `components/ui/Badge.jsx` — compact semantic status/severity label (border + tint passed via classes).
- `components/ui/Card.jsx` — `bodyClassName` now defaults to `px-5 py-4` and replaces the default padding instead of merging with it; this lets table cards use `p-0` without Tailwind utility conflicts. `AppShell.jsx` navigation item renamed from "Overview" to "Dashboard".
- `pages/DashboardPage.jsx` (index route `/`, replacing `OverviewPage.jsx`):
  - header with real user name and a working **Refresh** button (`RefreshCw` icon, loading state);
  - first-load status panel with spinner; request aborted on unmount; failure alert with **Retry**; if a refresh fails while data is already on screen, the alert appears above the retained data and Retry reloads it;
  - six stat cards: Total scans (with cancelled count), In progress (queued + running), Completed, Failed, URLs discovered, Active findings (false positives excluded);
  - **Severity distribution** card: five rows (Critical, High, Medium, Low, Informational) with counts, percentage of active findings, and restrained solid-color bars; shows an explanatory note while there are no active findings;
  - **Recent scans** table: target hostname + URL, mode, status badge, live URL count, live active-finding count, created time; honest empty state ("No scans yet") noting scan creation arrives with the Phase 2 crawler;
  - **Recent findings** table: title, rule ID, category, severity badge, confidence, source, affected URL, detected time; honest empty state noting analyzers arrive in later phases;
  - no placeholder numbers, no dead buttons; every control re-fetches or retries real data.

**Verification (executed 2026-12-19):**
- 13 new tests in `tests/test_dashboard.py` (DASH-01…03, DB-01) → **63 passed, 0 failed** in 13.63 s; `pip check` clean; frontend build succeeded (2258 modules, 517 ms).
- Live API smoke test: analyst account returned real zeros + empty lists; unauthenticated `401`; OpenAPI lists 6 paths.
- Desktop browser checks (6): zero-state, populated dashboard seeded with 4 scans / 9 URLs / 8 findings (1 false positive), Refresh, backend-down error + Retry recovery, no horizontal overflow / no console errors, screenshots + cleanup. Temporary verification rows in the local gitignored DB were deleted afterwards (DB counts back to 0).
- Test-fixture bug found and fixed (test helper built URL base without the port so a duplicate-URL insert was not a duplicate); no application defect.

**Current phase:** Phase 1 foundation complete — Module 1 is committed and pushed by the user (`8f98a5d`); the Dashboard foundation is implemented and tested, **awaiting user review**. **Next after approval:** Phase 2 – Module 2 (Website Crawler & URL Discovery).

---

## 11. Security Considerations

| Area | Control |
|---|---|
| Authorization to scan | `authorized=true` required on every scan; active mode additionally requires `active_confirmed=true` and UI warning; reminder that only permitted targets may be scanned |
| SSRF / target restrictions | Scheme allowlist, port policy, DNS resolution checks blocking loopback/private/link-local/reserved/unspecified/multicast targets by default, manual redirect re-validation, per-request guard checks |
| Lab testing exception | `ALLOW_PRIVATE_TARGETS=true` explicit opt-in for local Juice Shop/DVWA only; prominently displayed in UI/records |
| Scanning safety | Passive default; non-destructive payloads only in active mode; crawl depth/URL/request limits; rate limiting; timeouts; total scan budget |
| Credentials | Argon2id hashing; generic login errors; no passwords logged; sensitive file checks do not store file contents |
| Evidence hygiene | Only minimal sanitized evidence stored; no credentials/tokens/cookies values persisted |
| API security | JWT expiry, ownership checks on every scan/finding/report access, strict Pydantic validation, SQL via ORM parameterization |
| Secrets | `.env` only, gitignored; placeholder secret rejected outside development; ZAP API key never returned to frontend |
| Optional tooling | Native scanner fully functional when ZAP is absent; ZAP failures logged as events, never crash a scan |

Detailed threat reasoning is in [`ARCHITECTURE.md`](./ARCHITECTURE.md) Section 7.

---

## 12. Screenshots

Screenshots are captured from the running application during each UI module and stored under `docs/screenshots/`.

| Screenshot | File | Status |
|---|---|---|
| Login page | `docs/screenshots/01-login.png` | **Available** (captured 2026-12-19, desktop ~1300 px) |
| Register page | `docs/screenshots/02-register.png` | **Available** (captured 2026-12-19) |
| Authenticated Dashboard — populated state (real API aggregates; captured while temporary verification rows existed, removed afterwards) | `docs/screenshots/03-dashboard.png` | **Available** (captured 2026-12-19) |
| Logout confirmation dialog (over Dashboard) | `docs/screenshots/04-logout-confirm.png` | **Available** (recaptured 2026-12-19 after Dashboard rename) |
| Dashboard — real zero-state for a fresh account | `docs/screenshots/05-dashboard-empty.png` | **Available** (captured 2026-12-19) |
| New scan form with authorization warning | `docs/screenshots/06-new-scan.png` | Pending (Phase 2) |
| Crawl results | `docs/screenshots/07-crawl-results.png` | Pending (Phase 2) |
| Login page discovery results | `docs/screenshots/08-login-discovery.png` | Pending (Phase 3) |
| Security analyzer results | `docs/screenshots/09-analyzers.png` | Pending (Phase 4) |
| Vulnerability findings | `docs/screenshots/10-findings.png` | Pending (Phase 5) |
| ZAP integration status | `docs/screenshots/11-zap.png` | Pending (Phase 5) |
| Scan history and comparison | `docs/screenshots/12-history-compare.png` | Pending (Phase 6) |
| HTML and PDF reports | `docs/screenshots/13-reports.png` | Pending (Phase 6) |

> File names of pending screenshots may be adjusted when they are captured; the table is updated at that time. Screenshots are desktop-size captures of the running application; mobile-width verification is still pending.

---

## 13. Testing Methodology

1. **Unit tests** — target guard/SSRF classifier, URL normalization, detection heuristics, analyzers, risk mapping, report rendering helpers.
2. **API tests** — FastAPI TestClient: auth flows, authorization enforcement, ownership isolation, scan creation validation, pagination/filtering.
3. **Integration tests** — full scan lifecycle against controlled lab targets (OWASP Juice Shop primary, DVWA additional) with local Docker.
4. **Security tests** — SSRF bypass attempts (private IP literals, IPv6 mapped, redirects to internal hosts, non-http schemes, disallowed ports), authorization bypass, token tampering, access to other users' scans.
5. **Manual UI verification** — each page checked for empty/loading/error/success states, responsive layout, confirmation dialogs, and real-data accuracy.
6. **Regression testing** — previous module tests re-run after each new module.

Executed test cases and actual results are recorded in [`TESTING_DOCUMENTATION.md`](./TESTING_DOCUMENTATION.md).

---

## 14. Results

### Achieved so far (Phase 1 foundation complete; Dashboard foundation awaiting review — verified 2026-12-19)

| Area | Result |
|---|---|
| Backend automated tests | **63 passed, 0 failed** in 13.63 s (`pytest`, final regression run after dashboard tests); covers AUTH-01…AUTH-10, FND-01, FND-02, DASH-01…DASH-03, DB-01 and related security/settings unit tests. Module 1 milestone ran 50 tests (all passed, commit `8f98a5d`). |
| Dependency check | `pip check` → "No broken requirements found." (re-checked after dashboard foundation) |
| Frontend production build | `npm.cmd run build` succeeded after dashboard changes (Vite 8.4.4, 2258 modules, 517 ms, 0 errors; JS 296.92 kB / gzip 92.98 kB, CSS 22.94 kB / gzip 5.41 kB) |
| Live API smoke test | Health, register, login, authenticated `/me` and unauthenticated `401` verified in Module 1; dashboard foundation verified live `GET /api/v1/dashboard/summary` returns real zero-state for a fresh account and `401` without a token, with new tables created on restart without losing users |
| OpenAPI | 6 paths exposed (`/health`, `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`, `/dashboard/summary`); Swagger UI `/docs` returned 200 |
| Browser UI verification | Module 1: 12 desktop checks passed (protected redirect, validation, registration + auto sign-in, refresh persistence, logout dialog, wrong password, login, guest redirect, invalid-token cleanup, no console errors, screenshots). Dashboard foundation: 6 desktop checks passed (real zero-state, populated aggregates with false-positive exclusion and live counts, Refresh, backend-down error + Retry recovery, layout/console, screenshots + cleanup). Narrow/mobile viewport check remains pending. |
| Screenshots | `01-login.png`, `02-register.png`, `03-dashboard.png` (populated; temporary verification rows removed afterwards), `04-logout-confirm.png` (recaptured with Dashboard nav), `05-dashboard-empty.png` (real zero-state) under `docs/screenshots/`; outdated `03-overview.png` removed |
| Bugs found and fixed during testing | Module 1: 1 test-setup bug (environment override of `SECRET_KEY` in a unit test). Dashboard foundation: 1 test-fixture bug (URL base omitted the port so the duplicate-URL constraint test used two different URLs); fixed the helper; no application defects found in either step. |

Detailed executed test records: [`TESTING_DOCUMENTATION.md`](./TESTING_DOCUMENTATION.md). Remaining modules have no results yet.

---

## 15. Limitations

Planned/documented limitations (to be updated if any change during implementation):

- Authorized use only; the tool cannot verify legal permission itself.
- Passive checks cannot find vulnerabilities that require authenticated sessions or business-logic abuse.
- Active checks are intentionally conservative and may miss issues that deeper manual testing or a full ZAP active scan would find; "no findings" does not mean "secure".
- Fingerprint-based checks can produce suspected findings requiring manual verification; WebSentinel labels confidence explicitly.
- In-process background scan runner: scans are interrupted by a backend restart; single Uvicorn worker assumed.
- SSRF guard blocks restricted ranges by default; local lab testing requires explicit `ALLOW_PRIVATE_TARGETS=true`.
- DNS rebinding is reduced via re-validation but not fully eliminated without DNS pinning at connect time.
- JWT stored in browser `localStorage`; no server-side token revocation.
- SQLite is used for development; PostgreSQL is supported by design but must be verified before production use.
- ZAP features depend on a locally running ZAP instance; ZAP active scan availability is subject to ZAP's own configuration.

---

## 16. Future Enhancements

- Alembic migrations and verified PostgreSQL deployment.
- Authenticated crawling (user-supplied test accounts with secure secret handling) and session-aware scanning.
- Scheduled/recurring scans with email notifications.
- Role-based access control and team workspaces.
- Deeper active checks and authenticated ZAP scan policies.
- `HttpOnly` cookie-based auth with CSRF protection and refresh-token rotation.
- Exportable SARIF/JSON reports and CI/CD integration.
- DNS-pinned HTTP transport for complete SSRF hardening.
- Rich vulnerability knowledge base and trend analytics across scans.

---

## 17. References

- OWASP Top 10 (2021) — https://owasp.org/Top10/
- OWASP Web Security Testing Guide — https://owasp.org/www-project-web-security-testing-guide/
- OWASP Juice Shop — https://owasp.org/www-project-juice-shop/
- DVWA (Damn Vulnerable Web Application) — https://github.com/digininja/DVWA
- OWASP ZAP — https://www.zaproxy.org/
- FastAPI documentation — https://fastapi.tiangolo.com/
- SQLAlchemy 2.0 documentation — https://docs.sqlalchemy.org/
- MDN Web Docs: HTTP headers, cookies, SameSite — https://developer.mozilla.org/
- ReportLab documentation — https://docs.reportlab.com/

---

## 18. Document Revision History

| Date | Version | Change |
|---|---|---|
| 2026-12-19 | 0.1 | Initial project documentation created at project initiation (before Phase 1 implementation). |
| 2026-12-19 | 0.2 | Phase 1 – Module 1 documented as implemented: stack statuses, module status, implemented database/API counts, detailed backend/frontend implementation section, screenshot inventory, executed results. |
| 2026-12-19 | 0.3 | Module 1 marked verified complete after user commit/push (`8f98a5d`); Phase 1 Dashboard foundation documented: all five schema tables, `/api/v1/dashboard/summary` contracts and aggregation rules, `DashboardPage` replacing `OverviewPage`, updated stack/API/database/results/screenshot sections (63 tests, 6 endpoints, 6 dashboard browser checks), temporary verification data cleanup noted. |
