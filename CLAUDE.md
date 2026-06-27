# Vulnerable Web App

> **⚠️ WARNING — Educational use only.**
> This application is **deliberately insecure**. It contains 8 OWASP Top 10
> vulnerabilities that are exploitable by design. **Never** deploy to a public
> server, **never** point real users at it, and **never** use real credentials.
> Run only in an isolated lab environment for authorized security education.

## Project context

A hands-on security lab that lets students identify, exploit, and remediate
common web vulnerabilities in a working application. The codebase is small
enough to read in a single sitting but realistic enough to demonstrate real
attack techniques.

## Quick start

```powershell
# From the backend/ directory
cd backend
uv sync                              # install dependencies
uv run python app/main.py            # start the server
```

Then open <http://localhost:3001>.

The SQLite database (`vulnerable_app.db`) is created automatically at the
**project root** on first launch. Delete the file to reset the lab.

### Configuration

| Env var | Default | Purpose |
|---------|---------|---------|
| `PORT`  | `3001`  | Port the Uvicorn server binds to |

## Architecture overview

```
backend/                 FastAPI application package
  app/
    main.py              Entry point — sys.path bootstrap, middleware, mounts, init_db
    core/security.py     Password hashing (MD5, no salt)  ⚠️ VULN #5
    db/session.py        SQLite connection + schema init
    services/auth_service.py   signup() / login() business logic  ⚠️ VULN #1
    api/routes/auth.py   HTTP route handlers  ⚠️ VULN #2 / #3 / #6
frontend/
  templates/             HTML loaded from disk on every request (no caching)
    login.html           AJAX login (fetch + JSON)  ⚠️ VULN #8
    signup.html          Standard form POST
    dashboard.html       {{username}} placeholder, replaced server-side  ⚠️ VULN #2
  static/
    css/styles.css       Design system, split-screen layout, dashboard grid
    images/              PUCIT, blue, excaliat logos
vulnerable_app.db        SQLite database (created on first run)
```

The split is intentionally thin — three layers only (route → service → DB) so
students can trace any request end-to-end without indirection.

## Vulnerability map

All eight flaws are **intentional**. Do not "fix" them silently; the lab
relies on each being demonstrably exploitable.

| #  | Vulnerability            | Location                              |
|----|--------------------------|---------------------------------------|
| 1  | SQL Injection            | `app/services/auth_service.py` — `signup()` and `login()` build queries with string concatenation |
| 2  | Stored XSS               | `app/api/routes/auth.py:welcome_page()` — `{{username}}` substituted into dashboard HTML without escaping |
| 3  | Reflected XSS            | `app/api/routes/auth.py:search_user()` — `q` parameter interpolated into HTML response |
| 4  | Session Hijacking        | `app/main.py` — `SessionMiddleware(secret_key="super-secret-key-12345")` |
| 5  | Weak Password Storage    | `app/core/security.py:hash_password()` — unsalted MD5 |
| 6  | Exposed Database         | `app/api/routes/auth.py:download_db()` — no authentication check |
| 7  | No Rate Limiting         | Global — no throttling middleware is registered |
| 8  | CSRF                     | Global — no CSRF tokens, no SameSite cookie attribute |

## Frontend ↔ backend integration

| Flow    | Mechanism                                                     |
|---------|---------------------------------------------------------------|
| Login   | `login.html` intercepts submit, sends `fetch()` to `POST /login`, parses JSON, redirects via `window.location.href` on success or shows inline error on failure |
| Signup  | `signup.html` is a plain form (`action="/signup"`); password mismatch is checked client-side before submit; server returns 302 redirect to `/login` on success |
| Welcome | `welcome_page()` checks `user_id` in session, returns 302 to `/login` if missing, otherwise reads `dashboard.html` and substitutes `{{username}}` |
| Logout  | `GET /logout` clears the session and returns 302 to `/login` |
| Static  | `GET /static/css/*` and `GET /static/images/*` mounted at app boot |

## Security education context

This is a **sandbox**. Run it locally, in a VM, or in a container you control.
Do not expose it to the public internet. Use throwaway credentials — anyone
who can reach the app can also pull the database file from
`/download/db` and crack the MD5 hashes offline.

For exploitation walkthroughs, see `docs/EXPLOITS.md` (when present) and the
intentional-flaw references in `docs/prd.md` and `docs/tdd.md`.

## Specification hierarchy

| Document | Purpose |
|----------|---------|
| `docs/prd.md` | Product requirements, user stories, vulnerability catalogue |
| `docs/tdd.md` | Technical design — architecture, components, data flow |
| `.claude/specs/app-foundation.md` | Implementation specification (runtime behavior, visual design, acceptance criteria) |
| `.claude/specs/app-foundation-plan.md` | Step-by-step implementation plan |

When in doubt about *what* to build, read the spec. When in doubt about
*how* to build it, follow the plan.