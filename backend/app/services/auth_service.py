"""Authentication business logic.

⚠️ VULNERABILITY #1 — SQL Injection
SQL queries are constructed via string concatenation rather than
parameterized queries. This is intentional: a username like
``admin' OR '1'='1' --`` will bypass authentication in ``login``,
and a username containing ``', …, …)`` can inject into the INSERT
in ``signup``. Do NOT change this behavior — the SQL injection
flaw is the central teaching artifact of the lab.
"""

import sqlite3

from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from app.core.security import hash_password
from app.db.session import get_db


def signup(username: str, email: str, password: str):
    """Register a new user.

    Returns a RedirectResponse on success or an HTMLResponse with an
    error message on validation / UNIQUE-constraint failure.
    """
    if not username or not email or not password:
        return HTMLResponse(
            content="<h1>Error</h1><p>All fields are required.</p>",
            status_code=400,
        )

    hashed = hash_password(password)

    # ⚠️ String concatenation — VULNERABILITY #1
    query = (
        "INSERT INTO users (username, email, password) VALUES ('"
        + username
        + "', '"
        + email
        + "', '"
        + hashed
        + "')"
    )

    conn = get_db()
    try:
        conn.execute(query)
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return HTMLResponse(
            content="<h1>Error</h1><p>Username already exists.</p>",
            status_code=400,
        )
    except Exception as e:
        conn.close()
        return HTMLResponse(
            content=f"<h1>Error</h1><p>{e}</p>",
            status_code=500,
        )
    finally:
        try:
            conn.close()
        except Exception:
            pass

    return RedirectResponse(url="/login", status_code=302)


def login(request: Request, username: str, password: str):
    """Authenticate a user.

    Returns a JSONResponse so the client-side fetch handler can react
    dynamically (redirect on success, show inline error on failure).
    """
    if not username or not password:
        return JSONResponse(
            content={"success": False, "error": "Username and password are required."},
            status_code=400,
        )

    hashed = hash_password(password)

    # ⚠️ String concatenation — VULNERABILITY #1
    query = (
        "SELECT * FROM users WHERE username = '"
        + username
        + "' AND password = '"
        + hashed
        + "'"
    )

    conn = get_db()
    try:
        row = conn.execute(query).fetchone()
    except Exception as e:
        conn.close()
        return JSONResponse(
            content={"success": False, "error": str(e)},
            status_code=500,
        )
    finally:
        try:
            conn.close()
        except Exception:
            pass

    if row is None:
        return JSONResponse(
            content={"success": False, "error": "Invalid username or password."},
            status_code=401,
        )

    # Successful authentication — populate session
    request.session["user_id"] = row["id"]
    request.session["username"] = row["username"]
    request.session["email"] = row["email"]

    return JSONResponse(
        content={"success": True, "redirect": "/welcome"},
    )