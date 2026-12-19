# WebSentinel — System Architecture

> **Document status:** Living architecture document (updated 19 December 2026). The backend foundation, full database schema (all five tables), **Module 1 authentication**, and the **Phase 1 dashboard foundation** (aggregation endpoint + dashboard UI) are implemented. All scanning, analysis, ZAP, and reporting services remain planned as described below; implemented parts are listed in Section 3.1.
> This document is updated whenever a module changes the architecture.

---

## 1. Architecture at a Glance

WebSentinel is a **modular monolith** with two deployable parts and one optional external tool:

| Part | Technology | Responsibility |
|---|---|---|
| **Backend API + Scan Engine** | Python 3, FastAPI, Uvicorn, Pydantic, SQLAlchemy | Authentication, scan orchestration, crawling, discovery, analyzers, risk classification, report generation, persistence |
| **Frontend SPA** | React, JavaScript, Vite, Tailwind CSS | Dashboard, scan setup, results, findings, history, reports, authentication screens |
| **Database** | SQLite (default), PostgreSQL-ready | Users, scans, discovered URLs, findings, scan events |
| **Optional external tool** | OWASP ZAP (REST API) | Additional automated scanning; never required for the native scanner to work |

**Core design rule:** the native scanner must work completely on its own. OWASP ZAP is an *augmentation* that is queried through an adapter and normalized into the same `findings` table.

```mermaid
flowchart LR
    subgraph Client["Browser (React SPA)"]
        UI["Pages & Components"]
        APIClient["API Client (fetch/axios + JWT)"]
    end

    subgraph Server["FastAPI Backend (single Uvicorn process)"]
        API["Routers /api/v1"]
        Auth["Auth Service"]
        Svc["Scan Service & Job Runner"]
        Guard["Target Guard & Safe HTTP Client"]
        Engine["Native Scan Engine"]
        ZAP["ZAP Adapter"]
        Risk["Risk & Remediation Catalog"]
        Rep["Report Service (HTML / PDF)"]
        ORM["SQLAlchemy ORM"]
    end

    DB[("SQLite / PostgreSQL")]
    Target["Authorized Target Website"]
    ZAPExt["OWASP ZAP API (optional)"]

    UI --> APIClient --> API
    API --> Auth
    API --> Svc
    API --> Rep
    Svc --> Engine --> Guard
    Svc --> ZAP --> ZAPExt
    Guard --> Target
    Engine --> Risk
    ZAP --> Risk
    Svc --> ORM
    Auth --> ORM
    Rep --> ORM
    ORM --> DB
```

---

## 2. Design Principles

1. **Separation of concerns** — HTTP routing, business logic, scanning logic, risk classification, reporting, and persistence live in separate packages. A router never performs a scan; an analyzer never queries the database.
2. **Safe by default** — passive scanning is the default mode. Active scanning requires explicit authorization from the user. Every outbound request passes through the same target guard.
3. **Evidence-based findings** — a finding is only marked `confirmed` when deterministic evidence is captured. Otherwise it is `suspected` or `informational`. No finding is generated from a guess.
4. **No hardcoded data** — the dashboard, history, and reports read exclusively from the database.
5. **Optional dependencies stay optional** — if ZAP is down, unreachable, or not installed, scans still complete using the native engine and the UI reports ZAP as unavailable.
6. **Portable persistence** — SQLAlchemy 2.0 typed models with portable column types (no SQLite-only SQL), so switching `DATABASE_URL` to PostgreSQL is a configuration change plus a migration.

---

## 3. Planned Folder Structure

```text
WebSentinel/
├── backend/
│   ├── app/
│   │   ├── main.py                  # App factory, router registration, startup/shutdown
│   │   ├── core/
│   │   │   ├── config.py            # Pydantic Settings loaded from .env
│   │   │   ├── database.py          # Engine, SessionLocal, get_db dependency
│   │   │   ├── security.py          # Argon2id hashing, JWT create/verify
│   │   │   └── logging_config.py    # Structured application logging
│   │   ├── models/                  # SQLAlchemy models (User, Scan, DiscoveredUrl, Finding, ScanEvent)
│   │   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── api/
│   │   │   ├── deps.py              # get_current_user, pagination helpers
│   │   │   └── v1/
│   │   │       ├── auth.py
│   │   │       ├── scans.py
│   │   │       ├── findings.py
│   │   │       ├── dashboard.py
│   │   │       ├── reports.py
│   │   │       ├── zap.py
│   │   │       └── health.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── scan_service.py      # CRUD + validation + authorization checks
│   │   │   ├── report_service.py    # Aggregates data for HTML/PDF renderers
│   │   │   └── compare_service.py   # Scan comparison logic
│   │   ├── scanner/
│   │   │   ├── target_guard.py      # URL parsing, DNS resolution, SSRF policy
│   │   │   ├── safe_http.py         # Requests session: manual redirects, timeouts, rate limit
│   │   │   ├── crawl_runner.py      # Thread runner for background scans
│   │   │   ├── crawler.py           # Module 2
│   │   │   ├── login_discovery.py   # Module 3
│   │   │   ├── analyzers/
│   │   │   │   ├── headers.py       # Module 4
│   │   │   │   ├── tls.py           # Module 5
│   │   │   │   ├── cookies.py       # Module 6
│   │   │   │   ├── sensitive_files.py # Module 7
│   │   │   │   └── http_methods.py  # OPTIONS / insecure method checks
│   │   │   ├── vulnerability/
│   │   │   │   ├── sqli.py          # Module 8
│   │   │   │   ├── xss.py           # Module 8
│   │   │   │   ├── misconfiguration.py
│   │   │   │   └── info_disclosure.py
│   │   │   └── zap/
│   │   │       ├── client.py        # ZAP REST API client (optional)
│   │   │       └── mapper.py        # ZAP alerts -> normalized findings
│   │   ├── risk/
│   │   │   ├── taxonomy.py          # Severity, confidence, categories, rule IDs
│   │   │   └── remediation.py       # Remediation guidance per rule
│   │   └── reports/
│   │       ├── html_report.py
│   │       └── pdf_report.py        # ReportLab
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── styles/index.css
│   │   ├── api/                     # HTTP client & endpoint wrappers
│   │   ├── context/AuthContext.jsx
│   │   ├── components/
│   │   │   ├── layout/              # AppShell, Sidebar, Topbar
│   │   │   └── ui/                  # Button, Badge, Table, Modal, Alert, EmptyState, Spinner
│   │   ├── pages/                   # Login, Register, Dashboard, NewScan, Scans, ScanDetail, Findings, Reports, ZapIntegration
│   │   └── utils/
│   ├── public/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docker/                          # docker-compose files for Juice Shop, DVWA, ZAP (lab only)
├── scripts/                         # PowerShell helpers (run dev servers, seed, etc.)
├── docs/screenshots/                # Screenshots for README / project documentation
├── documentation/                   # Mandatory Markdown documentation set
├── .gitignore
├── CHANGELOG.md
└── README.md
```

Some folders above are created progressively; only the parts relevant to completed modules exist in code at any point in time.

### 3.1 Implemented Files (Phase 1 – Module 1 + Dashboard foundation, verified 2026-12-19)

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                       # create_app factory, lifespan table creation, CORS, exception handler
│   ├── core/
│   │   ├── config.py                 # pydantic-settings Settings + DEV_SECRET_KEY production guard
│   │   ├── database.py               # build_engine (+ SQLite PRAGMA foreign_keys=ON listener), engine, SessionLocal, get_db
│   │   ├── logging_config.py         # stdout logging configuration
│   │   └── security.py               # Argon2id hash/verify, JWT create/decode, dummy-hash timing helper
│   ├── models/
│   │   ├── __init__.py               # imports every model so Base.metadata registers all five tables
│   │   ├── base.py                   # Base, utcnow()
│   │   ├── enums.py                  # ScanStatus, ScanMode, PageType, Severity, Confidence, DetectionSource, EventLevel
│   │   ├── user.py                   # users
│   │   ├── scan.py                   # scans
│   │   ├── discovered_url.py         # discovered_urls (UNIQUE scan_id, normalized_url)
│   │   ├── finding.py                # findings
│   │   └── scan_event.py             # scan_events
│   ├── schemas/{__init__,auth,dashboard}.py  # auth schemas + DashboardSummary/RecentScan/RecentFinding
│   ├── services/{__init__,auth_service,dashboard_service}.py
│   └── api/
│       ├── deps.py                   # HTTPBearer, get_current_user, DbSession, CurrentUser
│       └── v1/{__init__,auth,health,dashboard}.py
├── tests/{__init__,conftest,test_auth,test_health,test_security,test_dashboard}.py
├── requirements.txt, requirements-dev.txt, pytest.ini, .env.example
└── .env (local only, gitignored)
frontend/
├── index.html, package.json, package-lock.json, vite.config.js, public/favicon.svg
└── src/
    ├── main.jsx, App.jsx, styles/index.css
    ├── api/{client,auth,dashboard}.js  # fetch wrapper + ApiError normalization, auth helpers, dashboard summary helper
    ├── context/AuthContext.jsx       # session restore via /auth/me, login, register (auto sign-in), logout
    ├── utils/validation.js           # client-side mirrors of backend auth rules
    ├── components/{ProtectedRoute,GuestRoute}.jsx
    ├── components/layout/{AuthLayout,AppShell}.jsx
    ├── components/ui/{Alert,Badge,Button,Card,ConfirmDialog,FullPageLoader,Input,Logo,PasswordInput,Spinner}.jsx
    └── pages/{LoginPage,RegisterPage,DashboardPage}.jsx
docs/screenshots/{01-login,02-register,03-dashboard,04-logout-confirm,05-dashboard-empty}.png
```

**Implemented routes:** `/login`, `/register` (only for guests, via `GuestRoute`); `/` (requires authentication via `ProtectedRoute`, rendered inside `AppShell` with `DashboardPage`); any unknown path redirects to `/`. The sidebar currently lists only "Dashboard" — planned modules are added to navigation when implemented. `OverviewPage.jsx` from Module 1 was replaced by `DashboardPage.jsx` in the dashboard foundation (the account identity remains visible in the sidebar user chip and page greeting).

**Dashboard data flow (implemented):** `DashboardPage` calls `GET /api/v1/dashboard/summary` with the Bearer token (Refresh re-fetches; a failure shows an inline error panel with Retry while keeping any previously loaded data visible). The FastAPI router delegates to `services/dashboard_service.py`, which runs user-scoped aggregate SQL (status `GROUP BY`, child-row counts, correlated count subqueries for the latest five scans, latest five active findings) and returns `DashboardSummary`. The page renders six stat cards, a CSS severity-distribution bar list, and compact recent-scans / recent-findings tables with honest empty states when lists are empty.

---

## 4. Frontend ↔ Backend Communication

- **Protocol:** HTTP/JSON REST under `/api/v1`.
- **Development:** React runs on Vite dev server (`http://localhost:5173`) and proxies `/api` to the FastAPI backend (`http://127.0.0.1:8000`) via `vite.config.js`, so the browser sees a single origin and no CORS configuration is needed in development. An explicit CORS allowlist (`CORS_ORIGINS`) is still configured for non-proxy setups.
- **Authentication (implemented):** JWT **Bearer access token** sent in the `Authorization` header. Details: HS256 via PyJWT, claims `sub`/`iat`/`exp`/`type`/`jti`, default lifetime 60 minutes (`ACCESS_TOKEN_EXPIRE_MINUTES`), `WWW-Authenticate: Bearer` on 401. Passwords are hashed with **Argon2id** (`pwdlib[argon2]`); plaintext passwords are never stored or logged. Login returns the same generic error for unknown email, wrong password, and inactive accounts, and performs a dummy hash verification when the email does not exist to reduce timing-based enumeration. `get_current_user` re-loads the user on every request and rejects missing/inactive users.
- **Token storage trade-off (implemented):** the SPA stores the token in `localStorage` under `wesentinel.access_token` for simplicity (survives refresh). On app start, `AuthContext` calls `GET /auth/me`; an invalid or expired token is discarded and the visitor is redirected to `/login` by `ProtectedRoute`. The token is sent only in the `Authorization` header, never in URLs. An XSS flaw in the frontend could steal the token; mitigations are React's default output escaping, no `dangerouslySetInnerHTML` on untrusted data, and a bounded token lifetime. Moving to `HttpOnly` cookies with CSRF protection is listed as a future enhancement.
- **Logout (implemented):** the UI shows a confirmation dialog, calls `POST /auth/logout` with the token, clears `localStorage`, and navigates to `/login`. JWTs are stateless: the server has no revocation list, so a copied token remains valid until expiry (documented limitation).
- **Error contract:** all API errors return a consistent JSON shape (`{"detail": ...}` for validation/auth errors, `{"detail": {"code": ..., "message": ...}}` for domain errors) with correct HTTP status codes.
- **Report downloads:** the SPA requests the report with the `Authorization` header as a binary response and triggers a browser download from a temporary object URL (no unauthenticated report links).

### Authentication flow

```mermaid
sequenceDiagram
    participant U as User (React)
    participant A as FastAPI /auth
    participant DB as Database
    U->>A: POST /api/v1/auth/register
    A->>A: Validate input, hash password (Argon2id)
    A->>DB: Insert user
    U->>A: POST /api/v1/auth/login
    A->>DB: Fetch user by email
    A->>A: Verify password hash
    A-->>U: access_token (JWT) + user
    U->>A: GET /api/v1/auth/me (Bearer token)
    A-->>U: Current user
    U->>U: Logout clears token and redirects to /login
```

Protected routes on the backend use a `get_current_user` dependency; protected routes on the frontend use a `ProtectedRoute` wrapper that redirects unauthenticated users to `/login`.

---

## 5. Backend Layers and Module Interactions

```mermaid
flowchart TD
    R["API Routers (validation, auth, HTTP status)"] --> S["Services (business logic, ownership checks)"]
    S --> ORM["ORM Models / Session"]
    S --> RUN["Scan Runner (background thread)"]
    RUN --> CRAWL["Crawler"]
    CRAWL --> GUARD["Target Guard + Safe HTTP Client"]
    CRAWL --> LC["Login Discovery"]
    CRAWL --> HDR["Header Analyzer"]
    CRAWL --> CK["Cookie Analyzer"]
    CRAWL --> TLS["TLS Analyzer"]
    CRAWL --> SF["Sensitive File / Directory Discovery"]
    CRAWL --> VD["Vulnerability Checks (passive / active)"]
    RUN --> ZAP["ZAP Adapter (optional)"]
    RUN --> RISK["Risk Normalization"]
    HDR --> RISK
    CK --> RISK
    TLS --> RISK
    SF --> RISK
    VD --> RISK
    ZAP --> RISK
    RISK --> F["Findings Writer"]
    F --> ORM
```

### Layer rules

| Layer | May do | Must not do |
|---|---|---|
| `api/` | Parse/validate requests with Pydantic, check auth, call services, shape responses | Contain scanning logic or raw SQL |
| `services/` | Enforce ownership, orchestrate, commit transactions | Make outbound HTTP requests to targets directly |
| `scanner/` | Perform safe HTTP requests, analysis, and produce *finding candidates* | Accept arbitrary unvalidated URLs; write to the DB directly |
| `risk/` | Map rule IDs to category/severity/confidence/impact/remediation | Invent CVSS scores |
| `reports/` | Render report data to HTML/PDF | Query the DB directly (receives data from `report_service`) |
| `models/` + `schemas/` | Persistence mapping and API contracts | Contain business logic |

### Module dependency map

| Module | Depends on | Produces |
|---|---|---|
| 1. Authentication | Database, config | Users, JWT-protected routes |
| 2. Website Crawler | Target Guard, Safe HTTP Client, scan record | `discovered_urls` (pages, links, titles, status codes) |
| 3. Login Page Discovery | Crawler pages, form parser | Page type + detection method + form & security observations on `discovered_urls` |
| 4. Header Analyzer | HTTPS responses per discovered URL | Header findings |
| 5. SSL/TLS Analyzer | Target hostname (socket + ssl) | TLS findings |
| 6. Cookie Analyzer | `Set-Cookie` headers captured by Safe HTTP Client | Cookie findings |
| 7. Sensitive File Discovery | Target Guard, Safe HTTP Client, known path list | Exposure findings |
| 8. Vulnerability Detection | Discovered URLs, forms, Safe HTTP Client, scan mode | Active/passive vulnerability findings |
| 9. ZAP Integration | Scan record, ZAP API availability | ZAP-sourced normalized findings |
| 10. Risk Assessment | Rule catalog | Severity, confidence, impact, remediation on every finding |
| 11. Dashboard | All tables | Aggregated real statistics |
| 12. Scan History & Comparison | `scans`, `findings` | History list, detail view, scan-to-scan diff |
| 13. Reports | Scan, findings, metadata | HTML and PDF reports |

---

## 6. Scan Execution Model

```mermaid
sequenceDiagram
    participant UI as React UI
    participant API as FastAPI
    participant DB as Database
    participant W as Scan Worker Thread
    participant T as Target Website
    UI->>API: POST /api/v1/scans (target, mode, authorized=true, limits)
    API->>API: Validate URL + Target Guard policy
    API->>DB: Insert Scan(status="queued")
    API-->>UI: 201 Scan
    API->>W: Submit scan job (ThreadPoolExecutor)
    W->>DB: status="running", started_at
    W->>T: Crawl & analyze within limits (rate-limited)
    W->>DB: Save discovered URLs / findings / events incrementally
    UI->>API: GET /api/v1/scans/{id}/status (poll every 2s)
    API-->>UI: status, progress stage, counters
    W->>DB: status="completed" or "failed", finished_at, duration
    UI->>API: Load findings, URLs, report
```

**Key decisions**

1. **In-process worker thread pool** (`ThreadPoolExecutor`, small fixed number of workers) instead of Celery/Redis. This keeps the project deployable on a student laptop with one command. Trade-off: background jobs do not survive a backend restart and do not scale across multiple Uvicorn workers.
2. **Single Uvicorn worker** for the demo deployment. The runner is designed so it can later be replaced by a real task queue without changing the scanner modules.
3. **Startup recovery:** on application startup, any scan still marked `running` or `queued` from a previous process is marked `failed` with the message "Interrupted by server restart" so the UI never shows a permanently stuck scan.
4. **Cancellation:** `POST /api/v1/scans/{id}/cancel` sets a cancellation flag that the worker checks between requests/checks; the scan ends with status `cancelled`.
5. **Progress updates:** the worker writes a `ScanEvent` row per stage and updates counters on the `Scan` row; the frontend polls a lightweight status endpoint. Server-Sent Events are deliberately avoided to keep the implementation simple and reliable.
6. **Every scan has hard limits:** max crawl depth, max URLs, max total requests, per-request timeout, delay between requests, and overall scan time budget. The 7th, 21st, 100th etc. request can never happen once a limit is reached.

---

## 7. Security Architecture

### 7.1 Target validation and SSRF protection

All target access flows through `scanner/target_guard.py` and `scanner/safe_http.py`:

1. **Scheme allowlist:** only `http` and `https`; no `file:`, `ftp:`, `gopher:`, `data:` etc. Userinfo in URLs is rejected.
2. **Port policy:** standard web ports (80, 443) plus explicitly configured lab ports (for Juice Shop/DVWA). Non-allowed ports are rejected so the scanner cannot become a port scanner.
3. **Hostname/IP resolution:** resolve the hostname via `socket.getaddrinfo` and inspect **every** returned address.
4. **Blocked address classes by default:** loopback (`127.0.0.0/8`, `::1`), private (`10/8`, `172.16/12`, `192.168/16`, `fc00::/7`), link-local (`169.254/16`, `fe80::/10`), unspecified (`0.0.0.0`, `::`), multicast, reserved, and IPv4-mapped IPv6 forms of the above. Works for both IPv4 and IPv6.
5. **Lab mode opt-in:** because Juice Shop and DVWA run on localhost during development, a single explicit setting `ALLOW_PRIVATE_TARGETS=false` exists in `.env` (default **off**). When enabled for lab testing, the UI and scan records clearly show that private-target mode was active. This setting is documented as a **development/testing option only**.
6. **Redirect handling:** automatic redirects are **disabled** in the HTTP client. Each redirect hop is re-validated by the guard before it is followed (prevents public → internal redirect SSRF), with a maximum hop count.
7. **Re-validation before requests:** the guard runs again before each new phase/major batch of requests to reduce DNS-rebinding exposure. Known limitation: Python's `requests` resolves DNS again at connect time, so full DNS-pinning is documented as a future hardening step.
8. **Response size limits:** responses are streamed and truncated (e.g., 2 MB) to avoid memory exhaustion from huge files.

### 7.2 Safe scanning policy

| Mode | What it does | Requirements |
|---|---|---|
| **Passive** (default) | Fetches pages like a normal visitor, inspects headers, cookies, forms, TLS, well-known files, and reflected/configured indicators visible in normal responses. No attack payloads. | User confirms authorization. |
| **Active** (opt-in) | Adds limited, non-destructive probes: harmless marker payloads for reflected XSS indicators, quote/boolean differentials for SQLi error indicators, HTTP method checks, and conservative form checks. No destructive queries, no `DROP`, no data modification, no brute force, no credential login attempts. | User confirms permission; active mode selected; warning shown; additional confirmation in UI; recorded in scan configuration. |

- Requests are **rate-limited** (configurable delay between requests, default conservative).
- **Timeouts** are enforced on every request and on the whole scan.
- **Passwords/credentials** submitted during detection are never recorded. Evidence stored for findings is sanitized/minimized (only the indicator needed to justify the finding).
- **Sensitive file discovery** checks only for existence/status/headers of well-known paths (e.g., `/.env`, `/backup.zip`, `/.git/HEAD`); it does **not** download or store file contents. Evidence records only the status code, content type/length, and a short non-sensitive marker.

### 7.3 Authentication & data protection

- Argon2id password hashing via `pwdlib[argon2]`.
- JWT signed with a secret loaded from `.env` (`SECRET_KEY`); the app refuses to start with the placeholder/default secret outside explicit development mode.
- Generic login error messages ("Invalid email or password") to avoid user enumeration.
- All scan endpoints verify that the scan belongs to the authenticated user.
- Secrets (`.env`, DB files, generated reports) are gitignored.
- ZAP API key is stored in `.env` and never sent to the frontend.

### 7.4 ZAP integration safety

- ZAP is only contacted through a configured URL (`ZAP_API_URL`, default `http://127.0.0.1:8090`) and API key.
- Passive ZAP scanning (`spider` + `passiveScan`) is the default. ZAP active scan is only triggered when the WebSentinel scan itself is an active scan with confirmed authorization, and ZAP's own `recurse`/attack limits are configured.
- If ZAP is not reachable, the ZAP phase is skipped, an event is logged, and native findings are still produced. A scan is **never** failed just because ZAP is unavailable.

---

## 8. Risk Normalization Model

All findings — native analyzers, vulnerability checks, and ZAP alerts — are written as rows in `findings` with:

- `rule_id` (stable identifier, e.g., `HDR-001`),
- `category` (e.g., Security Misconfiguration, Injection, Broken Access Control, Sensitive Data Exposure, Vulnerable Component, Other),
- `severity` — `critical | high | medium | low | informational`,
- `confidence` — `confirmed | suspected | informational` (plus `false_positive` available for user/triage marking),
- `evidence` (sanitized JSON/text),
- `detection_source` — `native | zap | combined`.

The severity methodology (documented in `PROJECT_DOCUMENTATION.md` and finalized in Module 10) is deterministic and rule-based. **No CVSS scores are invented.** ZAP alerts keep their reported risk mapped to WebSentinel severity; the original ZAP plugin ID and risk are preserved in evidence for traceability.

---

## 9. Configuration

All configuration is loaded from environment variables / `backend/.env` through Pydantic Settings (`backend/app/core/config.py`). The template lives in `backend/.env.example`; the real `.env` is gitignored.

| Variable | Purpose | Default | Consumed in |
|---|---|---|---|
| `APP_ENV` | `development` / `test` / `production` | `development` | Module 1 (secret-key guard) |
| `APP_VERSION` | Version reported by `/health` and OpenAPI | `0.1.0` | Module 1 |
| `API_V1_PREFIX` | Prefix for all API routes | `/api/v1` | Module 1 |
| `SECRET_KEY` | JWT signing secret; production refuses the dev/placeholder value or anything shorter than 32 characters | dev placeholder in development; must be set explicitly in production | Module 1 |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` | Module 1 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT lifetime | `60` | Module 1 |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./data/wesentinel.db` | Module 1 |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins | `http://localhost:5173,http://127.0.0.1:5173` | Module 1 |
| `ALLOW_PRIVATE_TARGETS` | Lab-only opt-in for private/loopback targets | `false` | Module 2 (planned) |
| `LAB_ALLOWED_PORTS` | Extra ports permitted in lab mode | `3000,8082` | Module 2 (planned) |
| `ZAP_ENABLED` | Enable ZAP integration | `false` | Module 9 (planned) |
| `ZAP_API_URL` / `ZAP_API_KEY` | ZAP connection | `http://127.0.0.1:8090` / empty | Module 9 (planned) |

Scan limit settings (`SCAN_MAX_DEPTH`, `SCAN_MAX_URLS`, `SCAN_MAX_REQUESTS`, `SCAN_REQUEST_TIMEOUT`, `SCAN_REQUEST_DELAY`, `SCAN_MAX_WORKERS`) will be added to `Settings` and `.env.example` in Module 2.

**Lab port assignments (verified free on the development machine on 2026-12-19):** Juice Shop `3000`, DVWA `8082`, ZAP API `8090`. Host ports `8080` and `8081` are occupied by unrelated containers already running on the laptop (`wordpress-app` and `jenkins-server`), so the lab stack deliberately avoids them.

A complete table is published in `README.md`; `.env.example` was created in Phase 1.

---

## 10. Technical Decisions Log

| # | Decision | Rationale | Alternatives considered |
|---|---|---|---|
| 1 | FastAPI + Pydantic + SQLAlchemy | Required stack; strong typing, automatic OpenAPI docs, clean dependency injection | Flask, Django |
| 2 | React + Vite + JavaScript + Tailwind | Required stack; Vite is fast and simple for a Windows student setup | Next.js (unnecessary SSR complexity) |
| 3 | Argon2id via `pwdlib[argon2]` | Modern recommendation; `passlib` is unmaintained and has known incompatibilities with recent Python/bcrypt versions | passlib[bcrypt] |
| 4 | JWT Bearer tokens | Stateless, simple SPA integration, easy testing | Server-side sessions + cookies |
| 5 | In-process thread-pool scan runner | Zero infrastructure beyond Python; easy to run and demonstrate | Celery + Redis, RQ, asyncio tasks |
| 6 | Manual redirect handling + target guard | Central SSRF control on every hop | `allow_redirects=True` |
| 7 | SQLite now, PostgreSQL-ready models | Simple local setup; portable SQLAlchemy types | PostgreSQL from day one |
| 8 | Polling for scan progress | Simple and robust; no long-lived connection issues | WebSockets, SSE |
| 9 | JSON columns for form details and scan config | Flexible, avoids premature normalization; supported by SQLite and PostgreSQL | Extra tables |
| 10 | ZAP via REST API adapter | Decouples external tool; optional by design | Running ZAP as a mandatory dependency |
| 11 | `httpx2` (not `httpx`) for Starlette `TestClient` | Starlette 1.11 deprecates plain `httpx` for `TestClient` and recommends `httpx2`; the switch removed the only test-runner deprecation warning | `httpx` |
| 12 | `extra="forbid"` on auth request schemas | Rejects mass-assignment/unknown fields (e.g., `is_active`, `is_admin`, `remember`) with `422` | Pydantic default (ignore extras) |
| 13 | Client-side validation mirrors backend rules | Immediate field-level feedback without a request; backend remains authoritative and its errors are mapped back to fields | Server-only validation |
| 14 | Generic login failures + dummy Argon2id verification for unknown emails | Prevents user enumeration through messages or obvious timing differences | Distinct "user not found" errors |
| 15 | `DATABASE_URL` read once at import to build the engine; tests set env before importing the app | Simple, predictable; tests use an isolated temp SQLite file and never touch dev data | Per-request engines |
| 16 | Implement the four remaining planned tables as the Phase 1 dashboard-foundation schema | Lets the dashboard aggregate real rows with SQL immediately (zero-state emerges naturally from empty tables) and validates uniqueness/FK behaviour early; services populating them arrive in Modules 2–9, with schema refinements documented if needed | Hardcoding zero responses (rejected — fake data); deferring the whole dashboard to Phase 6 (would break the Phase 1 roadmap step) |
| 17 | Enumerations as Python `StrEnum` constants stored in plain `VARCHAR` columns (no native DB enum or CHECK constraint) | Identical DDL on SQLite and PostgreSQL; values centralized in `models/enums.py`; write-time validation stays in services | Native PostgreSQL enums (not portable to SQLite); CHECK constraints (schema churn as values evolve) |
| 18 | Dashboard totals computed with user-scoped SQL aggregates; latest scans use correlated count subqueries; `false_positive` findings excluded from active metrics | Real, consistent numbers that never drift from stored scan counters; one round-trip set of small indexed queries; false-positive exclusion keeps the dashboard aligned with active findings | Loading ORM collections into Python (more memory); trusting `scans.urls_discovered`/`findings_count` counters (could be stale) |
| 19 | Enable SQLite `PRAGMA foreign_keys=ON` via a SQLAlchemy `connect` event listener in `build_engine` | Makes `ON DELETE CASCADE` / `SET NULL` actually enforced on SQLite, matching PostgreSQL behaviour; verified by cascade and set-null tests | ORM-level relationship cascades only (DB still inconsistent for direct SQL/other services) |

---

## 11. Known Architectural Limitations (to keep honest and documented)

- Background scan jobs are process-local: a backend restart interrupts running scans (handled by startup recovery marking them failed).
- DNS rebinding is mitigated but not fully eliminated by re-validation (requests resolves DNS itself at connect time).
- A single Uvicorn worker is assumed; running multiple workers would need an external job queue.
- JWT in `localStorage` is vulnerable to XSS in the frontend; no token revocation list is implemented (logout is client-side token discard).
- ZAP integration requires a running ZAP instance; active ZAP scanning is intentionally restricted.
- Lab mode (`ALLOW_PRIVATE_TARGETS=true`) is for local test ranges only and must be disabled for any real deployment.
- The `scans`, `discovered_urls`, `findings`, and `scan_events` tables exist as schema foundation only: until Modules 2–9 implement scan creation and analysis services, the dashboard honestly shows zeros and empty states.
- Dashboard "active" metrics exclude findings with `confidence = "false_positive"` by design; full finding triage endpoints (`PATCH /findings/{id}`) are still planned for a later module.

---

## 12. Revision History

| Date | Change |
|---|---|
| 2026-12-19 | Initial architecture document created (project initiation, before Phase 1 implementation). |
| 2026-12-19 | Module 1 implementation reflected: implemented file tree (Section 3.1), auth/token/logout behaviour, concrete configuration table with consumed-in column, new technical decisions 11–15. |
| 2026-12-19 | Phase 1 Dashboard foundation reflected: all five ORM models and SQLite FK enforcement, dashboard service/router/UI files, `DashboardPage` replacing `OverviewPage`, dashboard data-flow notes, technical decisions 16–19, limitations updated. |
