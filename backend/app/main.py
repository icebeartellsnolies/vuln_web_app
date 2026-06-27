"""Application entry point.

Run from any directory; ``backend/`` is added to ``sys.path`` at the
top of the file so the ``app`` package resolves correctly whether the
script is launched as ``uv run backend/app/main.py`` from the project
root or ``python app/main.py`` from inside ``backend/``.

⚠️ VULNERABILITY #4 — Session Hijacking
The session signing secret is a hardcoded, low-entropy string. This
is intentional; do not replace it with a randomly generated key.
"""

# --- sys.path bootstrap (must be first) -----------------------------------
import sys
from pathlib import Path

_BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

# Project root = parent of backend/
PROJECT_ROOT = _BACKEND_DIR.parent

# --- application imports --------------------------------------------------
import os

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.routes.auth import router as auth_router
from app.db.session import init_db

# --- FastAPI app ---------------------------------------------------------
app = FastAPI()

# ⚠️ VULNERABILITY #4: hardcoded weak session secret
app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key-12345",
)

# Routes
app.include_router(auth_router)

# Static assets (mounted relative to CWD so they work when launched
# from either the project root or from backend/).
app.mount(
    "/static/css",
    StaticFiles(directory=str(PROJECT_ROOT / "frontend" / "static" / "css")),
    name="css",
)
app.mount(
    "/static/images",
    StaticFiles(directory=str(PROJECT_ROOT / "frontend" / "static" / "images")),
    name="images",
)

# Initialize the database at module load (auto-create schema).
init_db()


# --- server entry --------------------------------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3001))
    uvicorn.run(app, host="0.0.0.0", port=port)