"""Public demo access model: per-session review sandboxes and a password-unlocked session.

Modes (S3_REVIEW_WRITES)
- unset (local default, V1.0 behaviour): reviews are stored in var_dir().
- "session" (public deployment): a visitor's reviews go to a private sandbox for that browser
  session only (a random id, not the typed name) under the system temp folder. Sandboxes are not
  shared, not persisted and never touch var_dir(). After the shared access password is entered,
  the session is unlocked for S3_ACCESS_TTL_S seconds: its reviews go to var_dir()/uat (UAT
  records, kept apart from the verified data) and Live Analysis may run (if the operator has
  also enabled it).

The password is never stored: S3_ACCESS_PBKDF2 holds "pbkdf2_sha256$<iterations>$<salt>$<hash>"
(base64), made with `python -m app.s3_ui.access`. It is checked on the server, attempts are rate
limited per client IP and in total, and the unlock lives only in server-side session state. A
shared password does not identify a person.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
import tempfile
import threading
import time
from collections import deque
from collections.abc import Mapping, MutableMapping
from pathlib import Path

from .review import var_dir

SESSION = "session"
SANDBOX_ID = "_sandbox_id"
UNLOCKED_UNTIL = "_unlocked_until"
ITERATIONS = 600_000
WINDOW_S = 900  # failed attempts are counted over 15 minutes
PER_IP_FAILURES = 5
TOTAL_FAILURES = 30


def mode() -> str:
    return SESSION if os.environ.get("S3_REVIEW_WRITES") == SESSION else ""


def ttl_s() -> int:
    return int(os.environ.get("S3_ACCESS_TTL_S", "1800"))


def configured() -> bool:
    return bool(os.environ.get("S3_ACCESS_PBKDF2", "").strip())


# password material
def make_hash(password: str, iterations: int = ITERATIONS, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    b64 = base64.b64encode
    return f"pbkdf2_sha256${iterations}${b64(salt).decode()}${b64(digest).decode()}"


def check_password(password: str, stored: str) -> bool:
    try:
        scheme, iterations, salt, expected = stored.strip().split("$")
        if scheme != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), base64.b64decode(salt), int(iterations)
        )
        return hmac.compare_digest(digest, base64.b64decode(expected))
    except (ValueError, TypeError):
        return False


# rate limiting (one replica, one process: an in-memory window is enough; it resets on restart)
class Limiter:
    def __init__(self, per_ip: int = PER_IP_FAILURES, total: int = TOTAL_FAILURES):
        self.per_ip, self.total = per_ip, total
        self._lock = threading.Lock()
        self._fails: dict[str, deque] = {}
        self._all: deque = deque()

    @staticmethod
    def _trim(q: deque, t: float) -> None:
        while q and t - q[0] > WINDOW_S:
            q.popleft()

    def blocked(self, ip: str, t: float | None = None) -> bool:
        t = time.monotonic() if t is None else t
        with self._lock:
            q = self._fails.get(ip, deque())
            self._trim(q, t)
            self._trim(self._all, t)
            return len(q) >= self.per_ip or len(self._all) >= self.total

    def fail(self, ip: str, t: float | None = None) -> None:
        t = time.monotonic() if t is None else t
        with self._lock:
            self._fails.setdefault(ip, deque()).append(t)
            self._all.append(t)


LIMITER = Limiter()


def client_ip(headers: Mapping[str, str]) -> str:
    """The client address added by the platform's proxy: the last X-Forwarded-For entry."""
    forwarded = {k.lower(): v for k, v in headers.items()}.get("x-forwarded-for", "")
    parts = [p.strip() for p in forwarded.split(",") if p.strip()]
    return parts[-1] if parts else "unknown"


# session state (server side; the browser only holds Streamlit's session connection)
def unlock(state: MutableMapping, password: str | None, ip: str, limiter: Limiter = LIMITER) -> str:
    """Return "" on success, otherwise the reason. The password is never stored or logged."""
    if not configured():
        return "No access password is configured on this server."
    if limiter.blocked(ip):
        return "Too many failed attempts. Try again in 15 minutes."
    if not password or not check_password(password, os.environ["S3_ACCESS_PBKDF2"]):
        limiter.fail(ip)
        return "The access password is not correct."
    state[UNLOCKED_UNTIL] = time.time() + ttl_s()
    return ""


PROFILE = "_profile"  # the PIN-verified profile (profiles.py); dropped whenever the session locks


def lock(state: MutableMapping) -> None:
    state.pop(UNLOCKED_UNTIL, None)
    state.pop(PROFILE, None)


def is_unlocked(state: Mapping) -> bool:
    return configured() and float(state.get(UNLOCKED_UNTIL, 0)) > time.time()


def review_root(state: MutableMapping) -> Path:
    """Where this session's review records are written."""
    if mode() != SESSION:
        return var_dir()
    if is_unlocked(state):
        return var_dir() / "uat"
    if SANDBOX_ID not in state:
        state[SANDBOX_ID] = secrets.token_hex(12)
    return Path(tempfile.gettempdir()) / "s3-sandbox" / state[SANDBOX_ID]


def workspace_label(state: Mapping) -> str:
    if mode() != SESSION:
        return ""
    if is_unlocked(state):
        if state.get(PROFILE):
            return "Profile workspace: your review records and Live runs are saved for you."
        return "UAT: choose your profile and enter its PIN to open your workspace."
    return "Demo sandbox: your review records are private to this browser session and not saved."


if __name__ == "__main__":  # python -m app.s3_ui.access  ->  value for the S3_ACCESS_PBKDF2 secret
    import getpass

    first = getpass.getpass("New access password (16+ characters): ")
    if len(first) < 16 or first != getpass.getpass("Repeat: "):
        raise SystemExit("Passwords differ or are shorter than 16 characters.")
    print(make_hash(first))
