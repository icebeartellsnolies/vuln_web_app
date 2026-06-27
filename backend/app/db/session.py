"""Database connection and schema initialization.

SQLite database stored at the project root as ``vulnerable_app.db``.
The file is created automatically if missing; the ``users`` table is
created with ``CREATE TABLE IF NOT EXISTS``.
"""

import sqlite3
from pathlib import Path

# Project root = parent of backend/ (this file lives at backend/app/db/session.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DB_PATH = PROJECT_ROOT / "vulnerable_app.db"


def get_db() -> sqlite3.Connection:
    """Open a SQLite connection with Row factory and shared-thread access."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the users table if it does not already exist."""
    conn = get_db()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                email    TEXT,
                password TEXT
            )
            """
        )
        conn.commit()
    finally:
        conn.close()