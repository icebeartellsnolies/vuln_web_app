"""Password hashing utilities.

⚠️ VULNERABILITY #5 — Weak Password Storage
MD5 without salt is used here deliberately for educational purposes.
Modern password storage should use bcrypt, argon2, or scrypt with a
unique per-user salt and a tuned work factor.
"""

import hashlib


def hash_password(password: str) -> str:
    """Return the MD5 hex digest of ``password`` (no salt)."""
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if MD5(plain) equals ``hashed``."""
    return hash_password(plain) == hashed