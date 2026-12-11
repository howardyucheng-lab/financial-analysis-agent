"""V1.0.2 profiles: a Netflix-style profile with a six-digit PIN, after the shared access password.

Used only in the public deployment (S3_REVIEW_WRITES=session with S3_ACCESS_PBKDF2 set). A profile
has a stable, immutable id (uuid4); Live runs and UAT review records belong to "profile:<id>" and
only a session that verified that profile's PIN may open them (checked on the server). Names are
unique after NFKC normalisation, whitespace folding and case folding.

PINs are stored as salted PBKDF2 hashes (access.make_hash); plaintext PINs are never stored or
logged. Failed attempts are stored in profiles.sqlite (they survive restarts and scale-to-zero):
5 failures within 15 minutes lock the profile for 15 minutes; 20 failures within 24 hours
deactivate it until the administrator reactivates it (app/s3_ui/admin.py).

A six-digit PIN is lightweight privacy protection for invited UAT users, not enterprise-grade
identity authentication; a profile does not establish a verified real-world identity. The system
owner can inspect every profile's records with Azure management access.
"""

from __future__ import annotations

import os
import re
import secrets
import sqlite3
import time
import unicodedata
import uuid
from collections.abc import MutableMapping
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from . import access
from .audit import AuditLog
from .identity import Identity
from .review import ReviewStore, var_dir

PIN = re.compile(r"\d{6}")
NAME_CHARS = re.compile(r"[\w .'-]+")
LOCK_WINDOW_S, LOCK_FAILURES = 900, 5
DAY_S, DAY_FAILURES = 86_400, 20
SESSION_KEY = access.PROFILE
PREFIX = "profile:"
NOTE = (
    "Your records are hidden from other users of this site; the system owner can inspect them for "
    "maintenance, quality assurance and auditing. A 6-digit PIN is lightweight privacy protection, "
    "not identity verification."
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS profiles (
    profile_id TEXT PRIMARY KEY,
    name_key TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    pin_hash TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    pin_set_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pin_failures (profile_id TEXT NOT NULL, at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS pin_failures_profile ON pin_failures (profile_id, at);
"""


class ProfileError(ValueError):
    pass


def iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def normalise(name: str | None) -> tuple[str, str]:
    """(display name, uniqueness key). Raises ProfileError for an unusable name."""
    display = " ".join(unicodedata.normalize("NFKC", name or "").split())
    if not 2 <= len(display) <= 40 or not NAME_CHARS.fullmatch(display):
        raise ProfileError(
            "Use 2-40 characters: letters, digits, spaces, '.', '-', '_' or an apostrophe."
        )
    return display, display.casefold()


def check_pin_format(pin: str | None) -> str:
    if not pin or not PIN.fullmatch(pin):
        raise ProfileError("The PIN must be exactly 6 digits.")
    return pin


def audit_log(var: Path | None = None) -> AuditLog:
    var = var or var_dir()
    return AuditLog(
        "_profiles",
        var / "audit" / "profiles",
        anchors=ReviewStore(var / "reviews.sqlite"),
        stream="profiles/operations",
        filename="_operations.jsonl",
    )


class ProfileStore:
    def __init__(self, path: Path | None = None, iterations: int = access.ITERATIONS):
        self.var = Path(path).parent if path else var_dir()
        self.path = Path(path or self.var / "profiles.sqlite")
        self.iterations = iterations
        self.path.parent.mkdir(parents=True, exist_ok=True)
        journal = os.environ.get("S3_SQLITE_JOURNAL", "WAL").upper()
        with closing(self._connect()) as db, db:
            db.execute(f"PRAGMA journal_mode={journal if journal in ('WAL', 'DELETE') else 'WAL'}")
            db.executescript(SCHEMA)
        self.audit = audit_log(self.var)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def _event(self, event: str, profile_id: str | None, outcome: str, actor=None, **details):
        self.audit.append(
            event,
            actor=actor,
            details={"profile_id": profile_id, "outcome": outcome, **details},
        )

    # reading
    def get(self, profile_id: str) -> dict | None:
        with closing(self._connect()) as db:
            row = db.execute("SELECT * FROM profiles WHERE profile_id=?", (profile_id,)).fetchone()
        return dict(row) if row else None

    def names(self) -> list[tuple[str, str]]:
        """(profile_id, display name) of active profiles, for the selection list."""
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT profile_id, display_name FROM profiles WHERE active=1 ORDER BY name_key"
            ).fetchall()
        return [(r["profile_id"], r["display_name"]) for r in rows]

    def all(self) -> list[dict]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT p.profile_id, p.display_name, p.active, p.created_at, p.pin_set_at,"
                " (SELECT COUNT(*) FROM pin_failures f WHERE f.profile_id=p.profile_id"
                "  AND f.at > ?) AS failures_24h FROM profiles p ORDER BY p.created_at",
                (time.time() - DAY_S,),
            ).fetchall()
        return [dict(r) for r in rows]

    def failures(self, profile_id: str, window_s: int, t: float | None = None) -> int:
        t = time.time() if t is None else t
        with closing(self._connect()) as db:
            return db.execute(
                "SELECT COUNT(*) FROM pin_failures WHERE profile_id=? AND at > ?",
                (profile_id, t - window_s),
            ).fetchone()[0]

    # changes
    def create(self, name: str | None, pin: str | None, pin_again: str | None = None) -> str:
        display, key = normalise(name)
        check_pin_format(pin)
        if pin_again is not None and pin_again != pin:
            raise ProfileError("The two PINs differ.")
        profile_id = str(uuid.uuid4())
        pin_hash = access.make_hash(pin, self.iterations)
        try:
            with closing(self._connect()) as db, db:
                db.execute(
                    "INSERT INTO profiles VALUES (?,?,?,?,1,?,?)",
                    (profile_id, key, display, pin_hash, iso(), iso()),
                )
        except sqlite3.IntegrityError:
            self._event("profile.create_refused", None, "duplicate_name")
            raise ProfileError("A profile with this name already exists.") from None
        self._event("profile.created", profile_id, "created", display_name=display)
        return profile_id

    def verify(self, profile_id: str, pin: str | None, t: float | None = None) -> str:
        """Return "" when the PIN is right, otherwise the reason. Failures are stored."""
        t = time.time() if t is None else t
        profile = self.get(profile_id)
        if not profile:
            return "Unknown profile."
        if not profile["active"]:
            self._event("profile.pin_refused", profile_id, "inactive")
            return "This profile is deactivated. Ask the administrator."
        if self.failures(profile_id, LOCK_WINDOW_S, t) >= LOCK_FAILURES:
            self._event("profile.pin_refused", profile_id, "locked")
            return "Too many wrong PINs for this profile. Try again in 15 minutes."
        if pin and PIN.fullmatch(pin) and access.check_password(pin, profile["pin_hash"]):
            with closing(self._connect()) as db, db:
                db.execute("DELETE FROM pin_failures WHERE profile_id=?", (profile_id,))
            self._event("profile.pin_verified", profile_id, "success")
            return ""
        with closing(self._connect()) as db, db:
            db.execute("INSERT INTO pin_failures VALUES (?,?)", (profile_id, t))
        self._event("profile.pin_failed", profile_id, "failure")
        if self.failures(profile_id, DAY_S, t) >= DAY_FAILURES:
            self._set_active(profile_id, False)
            self._event("profile.deactivated", profile_id, "automatic", reason="20 failures/24h")
            return "This profile is deactivated after too many wrong PINs. Ask the administrator."
        if self.failures(profile_id, LOCK_WINDOW_S, t) >= LOCK_FAILURES:
            self._event("profile.locked", profile_id, "locked", minutes=LOCK_WINDOW_S // 60)
            return "Too many wrong PINs for this profile. Try again in 15 minutes."
        return "The PIN is not correct."

    def _set_active(self, profile_id: str, active: bool) -> None:
        with closing(self._connect()) as db, db:
            db.execute("UPDATE profiles SET active=? WHERE profile_id=?", (int(active), profile_id))

    # administrator (admin.py only)
    def reset_pin(self, profile_id: str, actor: str) -> str:
        if not self.get(profile_id):
            raise ProfileError("Unknown profile.")
        pin = f"{secrets.randbelow(10**6):06d}"
        with closing(self._connect()) as db, db:
            db.execute(
                "UPDATE profiles SET pin_hash=?, pin_set_at=? WHERE profile_id=?",
                (access.make_hash(pin, self.iterations), iso(), profile_id),
            )
            db.execute("DELETE FROM pin_failures WHERE profile_id=?", (profile_id,))
        self._event("profile.pin_reset", profile_id, "reset", actor=actor)
        return pin

    def deactivate(self, profile_id: str, actor: str) -> None:
        if not self.get(profile_id):
            raise ProfileError("Unknown profile.")
        self._set_active(profile_id, False)
        self._event("profile.deactivated", profile_id, "administrator", actor=actor)

    def reactivate(self, profile_id: str, actor: str) -> None:
        if not self.get(profile_id):
            raise ProfileError("Unknown profile.")
        self._set_active(profile_id, True)
        with closing(self._connect()) as db, db:
            db.execute("DELETE FROM pin_failures WHERE profile_id=?", (profile_id,))
        self._event("profile.reactivated", profile_id, "administrator", actor=actor)


# session (server side)
def enabled() -> bool:
    return access.mode() == access.SESSION and access.configured()


def select(state: MutableMapping, profile: dict) -> None:
    state[SESSION_KEY] = {"id": profile["profile_id"], "name": profile["display_name"]}


def clear(state: MutableMapping) -> None:
    state.pop(SESSION_KEY, None)


def current(state: MutableMapping, store: ProfileStore | None = None) -> Identity | None:
    """The PIN-verified profile of this session, while the shared-password unlock is valid and
    the profile is still active; otherwise None (and the profile authorisation is dropped)."""
    chosen = state.get(SESSION_KEY)
    if not chosen:
        return None
    profile = (store or ProfileStore()).get(chosen["id"]) if access.is_unlocked(state) else None
    if not profile or not profile["active"]:
        clear(state)
        return None
    return Identity(PREFIX + profile["profile_id"], profile["display_name"], "profile", False)
