"""
Password hashing and verification.

Single Responsibility: password cryptography only — no database code.
Kept separate from database.py so hashing logic is reusable and testable
in isolation.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

PBKDF2_ITERATIONS = 100000


def hash_password(password: str) -> str:
    """Return 'salt$hash' using PBKDF2-SHA256."""
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        PBKDF2_ITERATIONS,
    ).hex()

    return salt + "$" + password_hash


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time verification against a 'salt$hash' string."""
    try:
        salt, original_hash = stored_hash.split("$")
    except (ValueError, AttributeError):
        return False

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        PBKDF2_ITERATIONS,
    ).hex()

    return hmac.compare_digest(new_hash, original_hash)
