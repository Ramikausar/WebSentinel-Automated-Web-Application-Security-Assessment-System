# WebSentinel

**WebSentinel – Automated Web Application Vulnerability Scanner** is a web-based security assessment platform for **authorized** testing of web applications. It crawls a permitted target, discovers pages and login portals, analyzes HTTP security configurations, performs safe vulnerability indicator checks, optionally integrates OWASP ZAP, classifies findings by risk, and produces dashboard views, scan history, comparisons, and HTML/PDF reports.

> **Project status (2026-12-19):** **Phase 1 foundation complete — Dashboard foundation awaiting review.** Module 1 (User Authentication) is verified and was committed/pushed by the user as `8f98a5d`; the Dashboard foundation (all five database tables, real `/api/v1/dashboard/summary` aggregates, and the Dashboard UI) is implemented and tested, awaiting review. **63 backend tests pass.** Modules 2–13 are not started. See [PROJECT_PROGRESS.md](documentation/PROJECT_PROGRESS.md).

> **Authorized use only.** Scan only websites you own or have explicit written permission to test. WebSentinel enforces authorization confirmation, passive scanning by default, restricted-target blocking, and scan limits — but it cannot verify your legal permission. You remain responsible for how you use it.

---

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Prerequisites (Windows)](#prerequisites-windows)
- [Installation and Running](#installation-and-running)
- [Configuration](#configuration)
- [Testing](#testing)
- [Documentation](#documentation)
- [Screenshots](#screenshots)
- [Limitations](#limitations)
- [Future Scope](#future-scope)
- [License / Academic Use](#license--academic-use)

---

## Features

Module status is tracked in [PROJECT_PROGRESS.md](documentation/PROJECT_PROGRESS.md) and [PROJECT_DOCUMENTATION.md](documentation/PROJECT_DOCUMENTATION.md).

1. **User Authentication** — **Verified complete (committed `8f98a5d`):** registration, login, Argon2id password hashing, JWT bearer authentication, protected backend routes and frontend routes, session persistence on refresh, logout with confirmation.
2. **Website Crawler & URL Discovery** — planned: depth/URL/request-limited crawling, internal link extraction, titles, HTTP status codes, URL deduplication, redirect/timeout/error handling.
3. **Login Page Detection & Discovery** — planned: probes common authentication paths and analyzes HTML forms/content (not just URL keywords) to identify login, registration, forgot-password, reset-password, account, and auth endpoints, with security observations.
4. **HTTP Security Header Analyzer** — planned: CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy.
5. **SSL/TLS Analyzer** — planned: HTTPS availability, certificate validity/expiry/hostname/issuer, safely measurable TLS details, HTTP→HTTPS redirect.
6. **Cookie & Session Security Analyzer** — planned: HttpOnly, Secure, SameSite, expiry, domain, path.
7. **Directory & Sensitive File Discovery** — planned: controlled existence checks (`robots.txt`, `sitemap.xml`, directory listing, public config/backup exposure) without storing sensitive contents.
8. **Common Vulnerability Detection** — planned: safe, non-destructive indicators for SQL injection, XSS, security misconfigurations, information disclosure, insecure HTTP methods, directory listing, exposed resources, insecure forms.
9. **OWASP ZAP Integration** — planned: optional REST API integration; ZAP alerts are normalized alongside native findings, and native scanning still works when ZAP is unavailable.
10. **Risk Assessment & Remediation** — planned: every finding includes rule ID, title, URL, category, severity, confidence, description, evidence, impact, remediation, detection source, and timestamp.
11. **Dashboard** — **Foundation implemented (awaiting review):** real-database totals for scans by status, discovered URLs, active findings (false positives excluded), severity distribution, latest five scans with live URL/finding counts, latest five active findings, honest zero/empty states for fresh accounts, Refresh and error/Retry handling. Full dashboard enhancements remain part of Phase 6.
12. **Scan History & Comparison** — planned: history with filters, durations, detail views, and scan-to-scan diff (new / resolved / persisting findings).
13. **Report Generation** — planned: HTML and ReportLab PDF reports with target info, metadata, configuration, summary, findings, evidence, remediation, methodology, and limitations.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python 3.14.6, FastAPI 0.168.3, Uvicorn 0.58.0, Pydantic 2.14.4, pydantic-settings 2.16.4, SQLAlchemy 2.1.10 |
| Auth | PyJWT 2.15.1, `pwdlib[argon2]` 0.4.2 (Argon2id), email-validator 2.4.0 |
| Scanning libraries (planned) | requests, BeautifulSoup4, lxml, Python `ssl`/`socket`, hashlib |
| Reports (planned) | ReportLab (PDF), self-contained HTML |
| Frontend | React 19.3.1 (JavaScript), Vite 8.4.4, Tailwind CSS 4.3.5 (`@tailwindcss/vite`), React Router 7.18.8, lucide-react 1.94.0 |
| Database | SQLite (default), PostgreSQL-ready via `DATABASE_URL` |
| External tool (optional) | OWASP ZAP REST API |
| Lab targets (planned) | OWASP Juice Shop, DVWA (Docker) |
| Testing | pytest 9.2.0, FastAPI TestClient via httpx2 2.18.1 |

---

## Architecture Overview

```text
React SPA (Vite, :5173)
      │  REST /api/v1 (JSON + JWT Bearer), Vite proxy
      ▼
FastAPI Backend (:8000)
  api/ ──► services/ ──► scanner/ (target_guard, safe_http, crawler, login_discovery, analyzers, vulnerability, zap)
      │         │              │
      │         ├──► reports/ (HTML, PDF)      └──► risk/ (taxonomy, remediation)
      │         └──► ThreadPoolExecutor scan runner (status + events in DB)
      ▼
SQLAlchemy 2.0 ──► SQLite (default) / PostgreSQL-ready
      ▲
      └── optional ZAP adapter ──► OWASP ZAP REST API (:8090)
```

- **Implemented today:** React auth + dashboard pages and app shell → FastAPI `/api/v1/auth/*`, `/api/v1/dashboard/summary`, and `/api/v1/health` → SQLAlchemy → SQLite with all five schema tables (`users`, `scans`, `discovered_urls`, `findings`, `scan_events`), created automatically on startup. The dashboard reads real aggregated rows; the tables for scans/URLs/findings/events are a schema foundation until Modules 2–9 populate them.
- **Passive by default**, active checks only with explicit authorization (Modules 2–9, planned).
- **SSRF-aware target guard** on every request and redirect hop (Module 2, planned).
- **ZAP is optional** — scans never fail because ZAP is unavailable (Module 9, planned).

See [ARCHITECTURE.md](documentation/ARCHITECTURE.md) for diagrams, the implemented file tree, and design decisions.

---

## Project Structure

```text
WebSentinel/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app factory, lifespan, CORS, 500 handler
│   │   ├── core/                   # config.py, database.py (SQLite FK pragma), logging_config.py, security.py
│   │   ├── models/                 # base.py, enums.py, user.py, scan.py, discovered_url.py, finding.py, scan_event.py
│   │   ├── schemas/                # auth.py, dashboard.py
│   │   ├── services/               # auth_service.py, dashboard_service.py
│   │   └── api/                    # deps.py, v1/auth.py, v1/health.py, v1/dashboard.py
│   ├── tests/                      # test_auth.py, test_health.py, test_security.py, test_dashboard.py
│   ├── requirements.txt            # pinned runtime dependencies
│   ├── requirements-dev.txt        # pytest + httpx2
│   ├── pytest.ini
│   ├── .env.example                # configuration template (copy to .env)
│   └── data/                       # local SQLite DB (gitignored, auto-created)
├── frontend/
│   ├── src/
│   │   ├── main.jsx, App.jsx
│   │   ├── api/                    # client.js (fetch wrapper + ApiError), auth.js, dashboard.js
│   │   ├── context/AuthContext.jsx
│   │   ├── utils/validation.js
│   │   ├── components/             # ProtectedRoute, GuestRoute, layout/, ui/ (incl. Badge)
│   │   ├── pages/                  # LoginPage, RegisterPage, DashboardPage
│   │   └── styles/index.css        # Tailwind v4 + design tokens
│   ├── public/favicon.svg
│   ├── index.html, vite.config.js, package.json, package-lock.json
├── docker/                         # Lab compose files for Juice Shop / DVWA / ZAP (planned)
├── scripts/                        # PowerShell helper scripts (planned)
├── docs/screenshots/               # 01-login.png … 05-dashboard-empty.png
├── documentation/
│   ├── PROJECT_DOCUMENTATION.md
│   ├── DEVELOPMENT_LOG.md
│   ├── PROJECT_PROGRESS.md
│   ├── API_DOCUMENTATION.md
│   ├── DATABASE_SCHEMA.md
│   ├── TESTING_DOCUMENTATION.md
│   └── ARCHITECTURE.md
├── CHANGELOG.md
├── README.md
└── .gitignore
```

---

## Prerequisites (Windows)

Verified on the development machine on 2026-12-19:

| Tool | Required | Found |
|---|---|---|
| Python | 3.12+ recommended | 3.14.6 (pip 26.3.1 in project venv); all backend packages installed from wheels |
| Node.js | 20+ | v24.19.0 |
| npm | Bundled with Node | 11.17.0 (use `npm.cmd` — see note) |
| Git | Any recent | 2.55.0.windows.3 |
| Docker Desktop | Needed only for Juice Shop/DVWA lab targets and optional ZAP container | 29.6.2 installed; daemon verified running on 2026-12-19. Existing unrelated containers (`wordpress-app` on `8080`, `jenkins-server` on `8081`) are not part of this project — lab tools use `3000`, `8082`, `8090` |
| VS Code | Recommended editor | — |

**PowerShell note:** if `npm --version` fails with "npm.ps1 cannot be loaded because running scripts is disabled", either run npm as `npm.cmd ...` (used throughout this README) or allow locally created scripts for your user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

The same policy can block `.\.venv\Scripts\Activate.ps1`; calling `.\.venv\Scripts\python.exe` directly always works.

---

## Installation and Running

Commands below were executed and verified on Windows/PowerShell on 2026-12-19.

### 1. Backend (terminal 1)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt   # or requirements.txt for runtime only
Copy-Item .env.example .env

# Generate a strong secret and paste it as SECRET_KEY=... in backend\.env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"

# Start the API (port 8000)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

- API base: `http://127.0.0.1:8000/api/v1`
- Swagger UI: `http://127.0.0.1:8000/docs` · OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- On first startup the SQLite database `backend/data/wesentinel.db` is created automatically with all five tables (`users`, `scans`, `discovered_urls`, `findings`, `scan_events`; existing databases receive new tables on restart). It is gitignored. SQLite foreign keys are enabled per connection so cascades work.
- The app runs in development with the built-in secret if `SECRET_KEY` is left unset, logging a warning; in `APP_ENV=production` it refuses to start with the built-in, placeholder, or short secret.

### 2. Frontend (terminal 2)

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

- App: `http://localhost:5173` (Vite proxies `/api` to `http://127.0.0.1:8000`).
- Open the app, you are redirected to `/login`; choose **Create an account** to register (8–128 character password). After registration you are signed in automatically and land on the Dashboard. A fresh account shows real zeros and empty states backed by `GET /api/v1/dashboard/summary`.

### Production build check

```powershell
cd frontend
npm.cmd run build   # outputs frontend/dist
```

---

## Configuration

Backend configuration lives in environment variables or `backend/.env` (gitignored). Template: `backend/.env.example`.

| Variable | Purpose | Default |
|---|---|---|
| `APP_ENV` | `development` / `test` / `production` | `development` |
| `APP_VERSION` | Version reported by `/health` and OpenAPI | `0.1.0` |
| `API_V1_PREFIX` | API route prefix | `/api/v1` |
| `SECRET_KEY` | JWT signing secret. **Mandatory in production** (min 32 chars, not a `change-me...` placeholder) | built-in dev secret (warning logged) |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime (1–1440) | `60` |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./data/wesentinel.db` |
| `CORS_ORIGINS` | Comma-separated allowed browser origins | `http://localhost:5173,http://127.0.0.1:5173` |
| `ALLOW_PRIVATE_TARGETS` | Lab-only opt-in for localhost/private targets (keep `false` normally; used from Module 2) | `false` |
| `LAB_ALLOWED_PORTS` | Extra ports permitted in lab mode (used from Module 2) | `3000,8082` |
| `ZAP_ENABLED` | Enable ZAP integration (used from Module 9) | `false` |
| `ZAP_API_URL` | ZAP API URL | `http://127.0.0.1:8090` |
| `ZAP_API_KEY` | ZAP API key | empty |

---

## Testing

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest        # 63 tests: auth API, health, security/settings, dashboard + schema
.\.venv\Scripts\python.exe -m pip check     # dependency consistency
```

- Last executed result (2026-12-19, after dashboard foundation): **63 passed, 0 failed** in 13.63 s, no warnings (50 Module 1 tests + 13 dashboard/schema tests).
- Tests run against a temporary SQLite database in the OS temp folder; they never touch `backend/data/wesentinel.db`.
- Executed test cases, manual UI checks, and pending checks are recorded in [TESTING_DOCUMENTATION.md](documentation/TESTING_DOCUMENTATION.md).

Lab testing plan (not executed yet): OWASP Juice Shop (primary, `http://localhost:3000`) and DVWA (additional, `http://localhost:8082`) via Docker, with optional OWASP ZAP (`http://localhost:8090`). These ports were chosen because host ports `8080` and `8081` are already occupied by unrelated running containers.

---

## Documentation

| Document | Contents |
|---|---|
| [PROJECT_DOCUMENTATION.md](documentation/PROJECT_DOCUMENTATION.md) | Complete project documentation: overview, problem, objectives, scope, stack, modules, design, implementation details, limitations, future work |
| [ARCHITECTURE.md](documentation/ARCHITECTURE.md) | Architecture diagrams, data flow, layers, implemented file tree, security architecture, technical decisions |
| [DATABASE_SCHEMA.md](documentation/DATABASE_SCHEMA.md) | Verified DDL for all five implemented tables (`users`, `scans`, `discovered_urls`, `findings`, `scan_events`), columns, relationships, indexes, constraints, design rationale, migration strategy |
| [API_DOCUMENTATION.md](documentation/API_DOCUMENTATION.md) | Implemented endpoints with actual contracts (6 of 22: health, auth, dashboard summary) and planned contracts for the rest, errors, status matrix |
| [TESTING_DOCUMENTATION.md](documentation/TESTING_DOCUMENTATION.md) | Testing strategy, environment, test cases with statuses, executed results (63 tests, browser checks), failure history |
| [DEVELOPMENT_LOG.md](documentation/DEVELOPMENT_LOG.md) | Chronological log of every development task (Entries 001–004) |
| [PROJECT_PROGRESS.md](documentation/PROJECT_PROGRESS.md) | Current status board, next task, blockers |
| [CHANGELOG.md](CHANGELOG.md) | Versioned Added / Changed / Fixed / Removed / Security / Documentation entries |

---

## Screenshots

Captured from the running application on 2026-12-19 (desktop width):

| Screenshot | File |
|---|---|
| Login page | [docs/screenshots/01-login.png](docs/screenshots/01-login.png) |
| Register page | [docs/screenshots/02-register.png](docs/screenshots/02-register.png) |
| Dashboard — populated with real API aggregates (temporary verification rows; removed afterwards) | [docs/screenshots/03-dashboard.png](docs/screenshots/03-dashboard.png) |
| Logout confirmation dialog (over Dashboard) | [docs/screenshots/04-logout-confirm.png](docs/screenshots/04-logout-confirm.png) |
| Dashboard — real zero-state for a fresh account | [docs/screenshots/05-dashboard-empty.png](docs/screenshots/05-dashboard-empty.png) |

Screenshots for scanning modules, findings, ZAP, history, and reports will be added as those modules are completed (see the table in [PROJECT_DOCUMENTATION.md](documentation/PROJECT_DOCUMENTATION.md#12-screenshots)).

---

## Limitations

- Authorized targets only; conservative active checks are not a substitute for full manual penetration testing.
- No authenticated crawling; findings requiring logged-in sessions are out of scope.
- Active mode uses non-destructive probes only and may miss issues needing deeper testing.
- In-process background worker (planned): running scans are interrupted by a backend restart; single Uvicorn worker assumed.
- Local lab testing requires explicitly enabling `ALLOW_PRIVATE_TARGETS`.
- JWTs are stored in `localStorage` (XSS trade-off documented); logout is stateless and there is no server-side token revocation list, so a copied token stays valid until expiry.
- SQLite for development; PostgreSQL support is by design and pending verification with migrations.
- ZAP features require a running ZAP instance and are optional.
- Narrow/mobile-width browser verification is still pending for the Module 1 and dashboard UI (responsive classes are implemented; desktop checks were run at ~1300 px).
- Dashboard populated screenshot was captured with temporary rows in the local gitignored DB (removed after verification); a fresh account genuinely shows zeros/empty states until scanning modules exist. The dashboard "active findings" metrics exclude findings marked `false_positive`.

---

## Future Scope

- Alembic migrations and verified PostgreSQL deployment.
- Authenticated crawling and scheduled/recurring scans.
- Role-based access control and team workspaces.
- `HttpOnly` cookie authentication with CSRF protection and token revocation.
- Deeper active checks / authenticated ZAP scan policies.
- SARIF/JSON exports and CI/CD integration.
- DNS-pinned HTTP transport for stronger SSRF protection.
- Trend analytics and richer vulnerability knowledge base.

---

## License / Academic Use

This project is developed as an MCA academic project. It is intended for **educational and authorized security assessment** purposes only. Do not use it against systems you do not own or have written permission to test.
