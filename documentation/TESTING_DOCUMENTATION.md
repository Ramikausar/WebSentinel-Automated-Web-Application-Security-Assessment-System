# WebSentinel — Testing Documentation

> **Current status (2026-12-19):** Phase 1 – Module 1 (backend + frontend authentication) has been tested. **50 backend tests executed, 50 passed**; desktop browser UI flows verified manually; frontend production build succeeded. Tests for later modules remain `Planned`.

---

## 1. Testing Strategy

| Level | Purpose | Tools | When |
|---|---|---|---|
| Unit tests | Verify isolated logic: target guard/SSRF classification, URL normalization, login-page heuristics, header/cookie analyzers, risk mapping, report helpers | pytest | Every module |
| API tests | Verify endpoints, validation, auth enforcement, ownership isolation, pagination/filtering | pytest + FastAPI `TestClient` | Every backend module |
| Integration tests | Full scan lifecycle against local lab targets | pytest (marked `integration`), live backend, Juice Shop / DVWA | Phase 2 onward |
| Security tests | SSRF bypass attempts, auth bypass, token tampering, cross-user access | pytest | Phase 1 (auth), Phase 2 (target guard), Phase 7 (full) |
| Manual UI verification | Empty/loading/error/success states, responsive layout, confirmations, real data accuracy | Browser + screenshots | Every UI module |
| Regression | Re-run all prior tests after each module | pytest | Every module |

**Testing rule:** tests are only recorded as passed after they have actually been executed successfully. Failures are recorded with cause and status.

---

## 2. Test Environment

| Component | Value |
|---|---|
| OS | Windows (PowerShell) |
| Python | 3.14.6; project virtualenv `backend/.venv` with pip 26.3.1 |
| Backend packages | fastapi 0.168.3, uvicorn 0.58.0, SQLAlchemy 2.1.10, pydantic 2.14.4, pydantic-settings 2.16.4, PyJWT 2.15.1, pwdlib[argon2] 0.4.2, email-validator 2.4.0 |
| Test packages | pytest 9.2.0, httpx2 2.18.1 (Starlette's TestClient recommends `httpx2`; plain `httpx` is deprecated for this use) |
| Node.js / npm | v24.19.0 / 11.17.0 (run via `npm.cmd` because `npm.ps1` is blocked by execution policy) |
| Frontend packages | react 19.3.1, react-dom 19.3.1, react-router-dom 7.18.8, lucide-react 1.94.0, vite 8.4.4, @vitejs/plugin-react 6.3.1, tailwindcss 4.3.5, @tailwindcss/vite 4.3.5 |
| Git | 2.55.0.windows.3 |
| Docker | 29.6.2 (client + server), Compose v5.3.1 — daemon **running** as of 2026-12-19 |
| Existing containers (not part of this project) | `jenkins-server` (`:8081`), `wordpress-app` (`:8080`), `wordpress-db` — left untouched |
| Backend URL | `http://127.0.0.1:8000` — **running and verified** during Module 1 testing |
| Frontend URL | `http://localhost:5173` — **running and verified** during Module 1 testing |
| Automated test DB | Temporary SQLite file per pytest session in the OS temp folder (`wesentinel_test_*`); schema dropped between tests and directory removed at session end. Never touches `backend/data`. |
| Development DB | `backend/data/wesentinel.db` (gitignored; created automatically on backend startup) |
| Primary lab target | OWASP Juice Shop — planned `http://localhost:3000` |
| Additional lab target | DVWA — planned `http://localhost:8082` |
| External tool | OWASP ZAP API — planned `http://localhost:8090` (disabled by default) |

> Lab ports were chosen after verifying host ports on the development machine: `8080` and `8081` are occupied by existing unrelated containers (`wordpress-app` and `jenkins-server`). Free ports verified on 2026-12-19: `3000` (Juice Shop), `8082` (DVWA), `8090` (ZAP API).

---

## 3. Planned Test Cases

Status values: `Planned`, `Passed`, `Failed`, `Blocked`, `Skipped`.

### 3.1 Phase 1 — Authentication & Foundation (Executed)

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| AUTH-01 | M1 | API | Register with valid name, email, password; normalization; no password fields returned | `201`, user returned without password fields | **Passed** |
| AUTH-02 | M1 | API | Register with duplicate email (including different case) | `409 EMAIL_TAKEN`, no second user | **Passed** |
| AUTH-03 | M1 | API | Registration validation: invalid emails, short/long/blank password, short/blank/long name, missing fields, unknown fields | `422` validation error pointing at the right field | **Passed** |
| AUTH-04 | M1 | Unit + DB | Password stored as Argon2id hash with unique salt; malformed hashes rejected | Stored hash starts `$argon2id$`, differs from password, verifies correctly | **Passed** |
| AUTH-05 | M1 | API | Login with correct credentials (case-insensitive email); extra fields rejected | `200` with access token, `bearer`, `expires_in`, user | **Passed** |
| AUTH-06 | M1 | API | Login with wrong password or unknown email | `401` with identical generic message and `WWW-Authenticate: Bearer` | **Passed** |
| AUTH-07 | M1 | API | `GET /auth/me` with valid token | `200` with current user matching registration | **Passed** |
| AUTH-08 | M1 | API + Unit | `GET /auth/me` with missing/malformed/wrong-scheme/tampered/expired/wrong-type token, token for deleted user, inactive user | `401 NOT_AUTHENTICATED` with `WWW-Authenticate: Bearer`; expired/tampered/forged token unit tests raise PyJWT errors | **Passed** |
| AUTH-09 | M1 | Security | Protected routes (`GET /auth/me`, `POST /auth/logout`) reject unauthenticated access | `401` on all protected routes | **Passed** |
| AUTH-10 | M1 | API | Logout responds successfully with valid token; stateless token behaviour documented | `200` message; token stays valid until expiry (no server-side revocation list) | **Passed** |
| FND-01 | Foundation | API | `GET /api/v1/health` | `200` with `{"status":"ok","app":"WebSentinel","version":"0.1.0"}` | **Passed** |
| FND-02 | Foundation | Unit | Production settings reject placeholder/weak/missing `SECRET_KEY`; development allows built-in dev secret; strong production secret accepted | `ValidationError` for weak secrets in production; strong secret accepted | **Passed** |

Additional unit tests executed in `tests/test_security.py`: Argon2id hash format and salting, malformed-hash handling, JWT round-trip, expired token rejection, tampered token rejection, token signed with a different secret, wrong token type, missing required claims, CORS origin list parsing. Additional API test: inactive users cannot log in or use an existing token. Total **50 tests** (33 auth API, 1 health, 16 security/settings unit).

### 3.2 Phase 2 — Crawler & Target Guard

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| GRD-01 | M2 | Unit | Reject non-http(s) schemes (`file:`, `ftp:`, `gopher:`, `javascript:`) | Blocked with `SCHEME_NOT_ALLOWED` | Planned |
| GRD-02 | M2 | Unit | Block loopback/private/link-local IPv4 literals (`127.0.0.1`, `10.x`, `192.168.x`, `169.254.x`) when lab mode off | Blocked | Planned |
| GRD-03 | M2 | Unit | Block IPv6 loopback/private/link-local and IPv4-mapped IPv6 forms (`::1`, `::ffff:127.0.0.1`, `fc00::`, `fe80::`) | Blocked | Planned |
| GRD-04 | M2 | Unit | Reject userinfo URLs and disallowed ports | Blocked | Planned |
| GRD-05 | M2 | Security | Redirect from allowed host to internal address is not followed | Redirect hop re-validation blocks request; finding/event recorded | Planned |
| GRD-06 | M2 | API | Target resolving to private IP (e.g., `localtest.me` style DNS) blocked when lab mode off | `403 TARGET_BLOCKED` | Planned |
| CRAWL-01 | M2 | Unit | URL normalization removes fragment, lowercases host, sorts query, dedupes | Duplicate URLs collapse to one normalized URL | Planned |
| CRAWL-02 | M2 | Integration | Crawl Juice Shop within depth 2 URL limit | Unique internal URLs stored with titles/status codes; limits not exceeded | Planned |
| CRAWL-03 | M2 | Integration | Crawl obeys max URL / max request / timeout budgets | Request counter stops at limit; status/time recorded | Planned |
| CRAWL-04 | M2 | Integration | Redirects, 404s, timeouts handled gracefully | Scan completes with events; no crash; error pages recorded appropriately | Planned |
| SCAN-01 | M2 | API | Create passive scan without `authorized=true` | `400` | Planned |
| SCAN-02 | M2 | API | Create active scan without `active_confirmed=true` | `400` | Planned |
| SCAN-03 | M2 | Security | User B cannot read/cancel/delete user A's scan | `404`/`403` | Planned |
| SCAN-04 | M2 | API | Cancel a running scan | Status becomes `cancelled`; worker stops early | Planned |

### 3.3 Phase 3 — Login Page Discovery

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| LOGIN-01 | M3 | Unit | URL containing "login" but with no login form is not classified as login | `page_type != login` | Planned |
| LOGIN-02 | M3 | Unit | Password + email/username field in same form classified as login via `form_structure` | `page_type = login` | Planned |
| LOGIN-03 | M3 | Unit | Registration form (password + confirmation, no current password) classified as `register` | `page_type = register` | Planned |
| LOGIN-04 | M3 | Unit | Forgot-password / reset-password forms identified | `forgot_password` / `reset_password` | Planned |
| LOGIN-05 | M3 | Unit | Security observations: password field over `http://` flagged, missing CSRF token indicator flagged, HTTPS + token present recorded | Correct observations with clear wording | Planned |
| LOGIN-06 | M3 | Integration | Discover Juice Shop login/registration pages via crawl and common-path probes | `/login` and related pages classified with form details | Planned |

### 3.4 Phase 4 — Security Analyzers

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| HDR-01 | M4 | Unit | Missing CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy flagged with correct rule IDs | Six findings with remediation | Planned |
| HDR-02 | M4 | Unit | Weak/misconfigured values (e.g., `X-Frame-Options: ALLOWALL`, `CSP: unsafe-inline`/`unsafe-eval`, `HSTS` without `max-age`/`includeSubDomains`) flagged | Findings describe the exact weakness | Planned |
| HDR-03 | M4 | Integration | Juice Shop response headers analyzed | Findings match actual observed headers | Planned |
| TLS-01 | M5 | Unit | Expired / hostname-mismatch / self-signed certificate detection (using local fixture certificates or mocks) | Correct findings/severity | Planned |
| TLS-02 | M5 | Integration | HTTPS target: certificate validity, expiry, issuer, hostname match recorded | Informational/valid result when healthy | Planned |
| TLS-03 | M5 | Integration | HTTP-only target: HTTPS availability and HTTP→HTTPS redirect checked and reported | Finding/observation recorded | Planned |
| CK-01 | M6 | Unit | Cookies missing `HttpOnly`, `Secure`, `SameSite` flagged; `Secure` on HTTPS checked | Correct findings with cookie name only (no values stored) | Planned |
| SF-01 | M7 | Unit | Existence checks store status/type/length only, never file contents | Evidence has no body content; sensitive path findings generated | Planned |
| SF-02 | M7 | Integration | `/.env`, `/.git/HEAD`, `/backup.zip`, directory listing probes against lab target | Exposed vs not-found handled accurately | Planned |

### 3.5 Phase 5 — Vulnerability Detection & ZAP

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| VULN-01 | M8 | Unit | XSS reflection detection with harmless marker payload (active mode) | `suspected`/`confirmed` only when marker is reflected with evidence | Planned |
| VULN-02 | M8 | Unit | Passive mode never sends active payloads | Request log contains only normal GET requests | Planned |
| VULN-03 | M8 | Unit | SQLi indicator detection via error-pattern differences (active mode) | `suspected` finding with minimal sanitized evidence; no data extraction | Planned |
| VULN-04 | M8 | Integration | Unsafe HTTP methods (e.g., `TRACE`/`PUT`/`DELETE` via `OPTIONS` or safe probe) reported | Insecure method finding | Planned |
| VULN-05 | M8 | Integration | Directory listing detection via response signatures | Finding with evidence | Planned |
| ZAP-01 | M9 | Unit | ZAP alert JSON mapped to finding fields (rule ID, severity, confidence, URL, evidence) | Normalized finding | Planned |
| ZAP-02 | M9 | Integration | ZAP unavailable: scan completes natively, event logged, UI shows unavailable | `zap_used=false`, scan `completed` | Planned |
| ZAP-03 | M9 | Integration | ZAP available: alerts imported, `zap_used=true`, combined results visible | Normalized ZAP findings persisted | Planned |

### 3.6 Phase 6 — Risk, Reports, Dashboard, History

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| RSK-01 | M10 | Unit | Every rule ID maps to severity, confidence rule, category, impact, remediation | Complete mapping; unknown IDs rejected in tests | Planned |
| DASH-01 | M11 | API | Dashboard totals equal SQL counts of real rows across scans/findings | Exact match with seeded test data | Planned |
| DASH-02 | M11 | Integration | New user dashboard shows zeros/empty states (no fake data) | Zero values + empty state UI | Planned |
| RPT-01 | M13 | API | HTML report contains target, date, duration, config, summary, findings, evidence, remediation, methodology, limitations | All sections present, valid HTML | Planned |
| RPT-02 | M13 | API | PDF report generated via ReportLab | `200`, `application/pdf`, starts with `%PDF`, non-empty pages | Planned |
| RPT-03 | M13 | Security | Report for another user's scan / non-existent scan | `404` | Planned |
| HIS-01 | M12 | API | Scan history filtering/sorting/pagination | Correct subsets and totals | Planned |
| HIS-02 | M12 | Unit | Scan comparison classifies new / resolved / persisting findings | Correct diff sets | Planned |

### 3.7 Phase 7 — Full System

| ID | Module | Type | Description | Expected result | Status |
|---|---|---|---|---|---|
| E2E-01 | All | Integration | Full workflow: register → login → scan Juice Shop (passive) → view URLs/login pages/findings → report → history → compare | Complete flow succeeds with real data | Planned |
| E2E-02 | All | Integration | Same workflow with ZAP unavailable and with ZAP available | Native scan works both times; ZAP adds findings only when available | Planned |
| E2E-03 | All | Regression | Full automated suite after all modules | All tests pass | Planned |
| SEC-01 | All | Security | Automated authorization/ownership/SSRF bypass suite | All blocked as designed | Planned |
| UI-01 | All | Manual | Every page: loading, empty, error, populated states; responsive check | No broken states; screenshots captured | Planned |

---

## 4. Executed Test Results

### 4.1 Automated tests

| Date | Test ID(s) / scope | Command | Result | Notes |
|---|---|---|---|---|
| 2026-12-19 | AUTH-01 … AUTH-10, FND-01, FND-02 + unit tests (50 total) | `cd backend; .\.venv\Scripts\python.exe -m pytest` | **50 passed, 0 failed** (3.53 s, final regression run) | First run: 49 passed / 1 failed due to a test-setup mistake (see below); fixed and re-run. No warnings on the final run. |
| 2026-12-19 | Dependency consistency | `.\.venv\Scripts\python.exe -m pip check` | **Passed** — "No broken requirements found." | — |
| 2026-12-19 | Frontend production build | `cd frontend; npm.cmd run build` | **Passed** — Vite 8.4.4 built in 542 ms; `dist/assets/index-*.js` 288.14 kB (gzip 90.94 kB), CSS 20.39 kB (gzip 4.93 kB) | No compile errors. |
| 2026-12-19 | Live API smoke test (uvicorn `:8000`) | PowerShell `Invoke-RestMethod` against running server | **Passed** — health `ok`; register `201 id=1`; login `bearer`, `expires_in=3600`, token length 217; `/me` returned user; `/me` without token → `401` | Ran against the real development SQLite DB. |
| 2026-12-19 | OpenAPI / Swagger | `GET /openapi.json`, `GET /docs` | **Passed** — OpenAPI 3.1.0, 5 paths listed, `/docs` HTTP 200 | Paths: health, register, login, logout, me. |

**Failure during development (recorded for honesty):** the first pytest run produced 49 passed / 1 failed — `test_development_allows_builtin_dev_secret` assumed the built-in default secret, but the test environment overrides `SECRET_KEY` via environment variables. This was a test bug, not an application bug; the test was corrected to pass the dev secret explicitly and assert the default separately. A Starlette deprecation warning about using `httpx` with `TestClient` was removed by switching the dev dependency to `httpx2` as Starlette recommends.

### 4.2 Manual UI verification (desktop browser, 2026-12-19)

| # | Flow | Steps | Observed result | Status |
|---|---|---|---|---|
| UI-M1-01 | Protected route redirect | Open `http://localhost:5173/` while signed out | Redirected to `/login`; login page rendered with form | **Passed** |
| UI-M1-02 | Login client validation | Submit empty login form | Inline errors "Email address is required." and "Password is required."; no network request | **Passed** |
| UI-M1-03 | Register validation | Enter invalid email, short password, mismatched confirmation | Inline errors for email, password length, and mismatch | **Passed** |
| UI-M1-04 | Registration + auto sign-in | Register `analyst@example.com` | `POST /auth/register` 201 → `POST /auth/login` 200 → redirected to `/`, Overview page shows real account data (name, email, member-since) | **Passed** |
| UI-M1-05 | Session persistence | Navigate again to `/` (full reload) with token in `localStorage` | `/auth/me` restored the session; Overview still displayed | **Passed** |
| UI-M1-06 | Logout dialog | Click "Sign out" → dialog appears → click "Cancel"; reopen → click "Sign out" | Cancel keeps session and closes dialog; confirm calls `/auth/logout`, clears token from `localStorage`, redirects to `/login` | **Passed** |
| UI-M1-07 | Wrong password | Log in with correct email + wrong password | Red alert "Invalid email or password." shown; stays on `/login` | **Passed** |
| UI-M1-08 | Login success | Log in with correct credentials | Redirected to `/`; Overview rendered | **Passed** |
| UI-M1-09 | Guest route redirect | Visit `/login` while authenticated | Redirected to `/` (Overview) | **Passed** |
| UI-M1-10 | Invalid stored token | Put `invalid.token.value` in `localStorage` and open `/` | `/auth/me` 401 → token cleared from `localStorage` → redirected to `/login` | **Passed** |
| UI-M1-11 | Console errors | Read browser console after all flows | No console errors (only React DevTools info message) | **Passed** |
| UI-M1-12 | Screenshots | Capture login, register, overview, logout dialog | Saved to `docs/screenshots/01-login.png`, `02-register.png`, `03-overview.png`, `04-logout-confirm.png` | **Passed** |
| UI-M1-13 | Narrow/mobile viewport | Toggle sidebar at mobile width | Not executed in a real narrow viewport during this module (responsive classes reviewed in code: hidden sidebar + overlay below `lg`, grid collapses to one column). | **Pending manual check** |

---

## 5. Known Limitations and Environment Notes

- **Docker daemon was not running at initiation** but was verified running later the same day (see `DEVELOPMENT_LOG.md` Entry 002). Integration tests depending on Juice Shop/DVWA/ZAP still require creating the lab containers in Phase 2+; none has been marked complete (they remain `Planned`).
- `npm.ps1` cannot execute under the current PowerShell execution policy; use `npm.cmd ...` or set `RemoteSigned` for `CurrentUser`.
- Python 3.14 compatibility: all Phase 1 backend dependencies installed successfully with prebuilt wheels; no fallback Python version was needed.
- Planned integration tests against localhost lab targets will require `ALLOW_PRIVATE_TARGETS=true` in the test environment only.
- Mobile/narrow-width browser verification of the Module 1 UI is pending (UI-M1-13); it will be performed during the dashboard-foundation step or Phase 7 when viewport testing is available.

---

## 6. Regression Policy

After every module:
1. Run the full automated test suite (`pytest`) for the backend.
2. Re-run prior module API checks where the new module touches shared code (models, auth dependency, scan runner, HTTP client).
3. Record executed tests and results in Section 4 and in `DEVELOPMENT_LOG.md`.
4. Verify manually at least one existing page/flow on the frontend when UI code changed.
5. If any regression occurs, fix it before declaring the module complete and record the bug and fix in `DEVELOPMENT_LOG.md`.

---

## 7. Revision History

| Date | Change |
|---|---|
| 2026-12-19 | Initial testing strategy, environment, and planned test cases created. No tests executed yet. |
| 2026-12-19 | Phase 1 – Module 1 testing recorded: 50/50 backend tests passed, frontend build passed, live API smoke test and 12 desktop UI checks passed, 1 mobile-viewport check pending; environment versions and executed results added. |
