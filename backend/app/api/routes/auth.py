"""HTTP route handlers.

This module wires URL paths to handlers. Vulnerabilities deliberately
left intact here:

- VULN #2 (Stored XSS):      welcome_page() substitutes ``{{username}}``
                              into the dashboard HTML without escaping.
- VULN #3 (Reflected XSS):   search_user() reflects the ``q`` query
                              parameter directly into the HTML response.
- VULN #6 (Exposed DB):      download_db() serves the SQLite file with
                              no authentication check.
"""

from pathlib import Path

from fastapi import APIRouter, Form, Request
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    RedirectResponse,
)

from app.services import auth_service

router = APIRouter()

# Project root contains frontend/templates and vulnerable_app.db.
# This file lives at backend/app/api/routes/auth.py — five ``.parent``
# hops land us back at the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "frontend" / "templates"
DB_PATH = PROJECT_ROOT / "vulnerable_app.db"


def _read_template(name: str) -> str:
    """Load a template file from disk on every request (no caching)."""
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------
@router.get("/", response_class=RedirectResponse)
def index() -> RedirectResponse:
    """Redirect the root URL to the signup page."""
    return RedirectResponse(url="/signup", status_code=302)


# ---------------------------------------------------------------------------
# Signup
# ---------------------------------------------------------------------------
@router.get("/signup", response_class=HTMLResponse)
def signup_page() -> HTMLResponse:
    """Serve the signup form."""
    return HTMLResponse(content=_read_template("signup.html"))


@router.post("/signup")
def signup_post(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
):
    """Process a registration submission (standard form POST → redirect)."""
    return auth_service.signup(username, email, password)


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------
@router.get("/login", response_class=HTMLResponse)
def login_page() -> HTMLResponse:
    """Serve the login form."""
    return HTMLResponse(content=_read_template("login.html"))


@router.post("/login")
def login_post(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    """Process a login submission (JSON response for client-side fetch)."""
    return auth_service.login(request, username, password)


# ---------------------------------------------------------------------------
# Database download — VULNERABILITY #6 (no authentication)
# ---------------------------------------------------------------------------
@router.get("/download/db")
def download_db() -> FileResponse:
    """Serve the SQLite database file directly. No auth check."""
    return FileResponse(
        path=str(DB_PATH),
        filename="vulnerable_app.db",
        media_type="application/octet-stream",
    )


# ---------------------------------------------------------------------------
# Search — VULNERABILITY #3 (reflected XSS)
# ---------------------------------------------------------------------------
@router.get("/search", response_class=HTMLResponse)
def search_user(q: str = "") -> HTMLResponse:
    """Search users by username or email.

    ⚠️ VULNERABILITY #3: the ``q`` parameter is interpolated into the
    HTML response without escaping. A payload such as
    ``/search?q=<img src=x onerror=alert(1)>`` executes immediately.
    """
    try:
        # ⚠️ String concatenation — VULNERABILITY #1 (also applies here)
        query = (
            "SELECT username, email FROM users WHERE username LIKE '%"
            + q
            + "%' OR email LIKE '%"
            + q
            + "%'"
        )
        conn = __import__("app.db.session", fromlist=["get_db"]).get_db()
        try:
            rows = conn.execute(query).fetchall()
        finally:
            conn.close()

        items = "".join(
            f"<li>{row[0]} ({row[1]})</li>" for row in rows
        )
        body = (
            "<html><body>"
            f"<h2>Search Results for: {q}</h2>"
            f"<ul>{items}</ul>"
            "</body></html>"
        )
        return HTMLResponse(content=body)
    except Exception as e:
        # Information leakage on error.
        return HTMLResponse(content=f"<h1>Error</h1><pre>{e}</pre>")


# ---------------------------------------------------------------------------
# Dashboard — VULNERABILITY #2 (stored XSS)
# ---------------------------------------------------------------------------
@router.get("/welcome", response_class=HTMLResponse)
def welcome_page(request: Request):
    """Render the protected dashboard for authenticated users."""
    if "user_id" not in request.session:
        return RedirectResponse(url="/login", status_code=302)

    html_content = _read_template("dashboard.html")
    username = request.session.get("username", "")

    # ⚠️ String substitution without escaping — VULNERABILITY #2
    html_content = html_content.replace("{{username}}", username)

    return HTMLResponse(content=html_content)


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------
@router.get("/logout", response_class=RedirectResponse)
def logout(request: Request) -> RedirectResponse:
    """Clear the session and redirect to the login page."""
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)