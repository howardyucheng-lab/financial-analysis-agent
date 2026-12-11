"""Human review: per-question decisions, reviewer notes and the report approval gate.

Everything a reviewer does is stored apart from the engine output, in var/reviews.sqlite:
- The saved AI result (run folder) is only read, never written.
- Tables are append-only (SQLite triggers refuse UPDATE and DELETE). A changed decision is a new
  row; the newest row per question is the current decision, and every earlier row stays as
  history.
- A report decision records the newest question-decision id it was based on. Any later question
  decision makes it superseded (the report returns to In review); the row itself is kept.
- Every row belongs to one source ("demo" or "live") and one reviewer workspace (user_id), so
  Cached Demo and Live reviews, and different reviewers, never share decisions, notes, report
  decisions or audit trails.
- Reviewer identity is self-entered in V1 and stored with identity_verified = 0 (not verified).
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import presentation as p
from . import sensitive
from .audit import AuditLog, safe_name
from .identity import LOCAL, Identity
from .run_store import APP, RunView

DECISIONS = {
    "approve": "Approve",
    "reject": "Reject",
    "further_investigation": "Further Investigation Required",
}
DECISION_TONES = {"approve": "success", "reject": "error", "further_investigation": "warning"}
NOT_REVIEWED = "Not reviewed"
NOTE_REQUIRED = {"reject", "further_investigation"}
NOTE_CATEGORIES = {"agree": "Agree", "disagree": "Disagree", "follow_up": "Needs follow-up"}
REPORT_STATES = {
    "draft": ("Not started", "neutral"),
    "in_review": ("In review", "data"),
    "approved": ("Approved", "success"),
    "rejected": ("Returned · rejected", "error"),
    "further_investigation": ("Returned · further investigation", "warning"),
}
REPORT_DECISION_STATE = {
    "approve": "approved",
    "reject": "rejected",
    "further_investigation": "further_investigation",
}
APPROVAL_STATEMENT = (
    "Approval means a person reviewed this report. It does not mean the system's conclusions are "
    "correct, and it is not a credit decision."
)
NO_QUESTION_STATEMENT = (
    "I confirm that this run selected no investigation question because no screening signal was "
    "flagged, and that I reviewed the screening result. This is not a credit decision."
)
NO_QUESTION_LABEL = "Approved · no investigation questions"
IDENTITY_NOTE = (
    "Reviewer name is self-entered and not verified in V1. Each name has its own review workspace."
)
SOURCES = ("demo", "live")
MAX_TEXT = 4000

SCHEMA = """
CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'demo',
    user_id TEXT NOT NULL DEFAULT 'local:default',
    question_id TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('approve', 'reject', 'further_investigation')),
    note TEXT NOT NULL DEFAULT '',
    reviewer TEXT NOT NULL,
    identity_verified INTEGER NOT NULL DEFAULT 0,
    candidates_acknowledged INTEGER NOT NULL DEFAULT 0,
    report_sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS report_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'demo',
    user_id TEXT NOT NULL DEFAULT 'local:default',
    decision TEXT NOT NULL CHECK (decision IN ('approve', 'reject', 'further_investigation')),
    note TEXT NOT NULL DEFAULT '',
    reviewer TEXT NOT NULL,
    identity_verified INTEGER NOT NULL DEFAULT 0,
    statement_confirmed INTEGER NOT NULL DEFAULT 0,
    acknowledged_signals TEXT NOT NULL DEFAULT '',
    based_on_decision_id INTEGER NOT NULL,
    report_sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'demo',
    user_id TEXT NOT NULL DEFAULT 'local:default',
    question_id TEXT NOT NULL,
    target TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('agree', 'disagree', 'follow_up')),
    text TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    identity_verified INTEGER NOT NULL DEFAULT 0,
    report_sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_anchors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    seq INTEGER NOT NULL,
    hash TEXT NOT NULL
);
"""
APPEND_ONLY = "".join(
    f"""
CREATE TRIGGER IF NOT EXISTS {table}_no_update BEFORE UPDATE ON {table}
BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
CREATE TRIGGER IF NOT EXISTS {table}_no_delete BEFORE DELETE ON {table}
BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
"""
    for table in ("decisions", "report_decisions", "notes", "audit_anchors")
)


class ReviewError(ValueError):
    """A review action was refused; .problems lists every reason, worded for the reviewer."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def var_dir() -> Path:
    """Runtime data folder (gitignored). S3_VAR_DIR overrides it, e.g. in tests."""
    return Path(os.environ.get("S3_VAR_DIR") or APP.parent / "var")


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


class ReviewStore:
    def __init__(self, path: Path | None = None):
        self.path = Path(path or var_dir() / "reviews.sqlite")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            # WAL needs shared memory and does not work on network file systems (Azure Files):
            # the deployment sets S3_SQLITE_JOURNAL=DELETE.
            journal = os.environ.get("S3_SQLITE_JOURNAL", "WAL").upper()
            db.execute(f"PRAGMA journal_mode={journal if journal in ('WAL', 'DELETE') else 'WAL'}")
            db.executescript(SCHEMA)
            for table in ("decisions", "report_decisions", "notes"):  # M2 databases
                cols = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
                if "user_id" not in cols:
                    db.execute(
                        f"ALTER TABLE {table} ADD COLUMN source TEXT NOT NULL DEFAULT 'demo'"
                    )
                    db.execute(
                        f"ALTER TABLE {table} ADD COLUMN user_id TEXT NOT NULL "
                        "DEFAULT 'local:default'"
                    )
            cols = {r[1] for r in db.execute("PRAGMA table_info(report_decisions)")}
            if "acknowledged_signals" not in cols:  # M3 databases
                db.execute(
                    "ALTER TABLE report_decisions ADD COLUMN acknowledged_signals TEXT NOT NULL "
                    "DEFAULT ''"
                )
            db.executescript(APPEND_ONLY)
            db.commit()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def _rows(self, sql: str, args: tuple = ()) -> list[dict]:
        with closing(self._connect()) as db:
            return [dict(r) for r in db.execute(sql, args)]

    def _insert(self, table: str, row: dict) -> dict:
        cols = ", ".join(row)
        marks = ", ".join("?" for _ in row)
        with closing(self._connect()) as db, db:
            cur = db.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(row.values()))
            row = {"id": cur.lastrowid, **row}
        return row

    # reads: every query is scoped to one (run, source, reviewer workspace)
    SCOPE = "run_id=? AND source=? AND user_id=?"

    def decision_history(self, scope: tuple, question_id: str | None = None) -> list[dict]:
        if question_id:
            return self._rows(
                f"SELECT * FROM decisions WHERE {self.SCOPE} AND question_id=? ORDER BY id",
                (*scope, question_id),
            )
        return self._rows(f"SELECT * FROM decisions WHERE {self.SCOPE} ORDER BY id", scope)

    def current_decisions(self, scope: tuple) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for row in self.decision_history(scope):
            out[row["question_id"]] = row
        return out

    def report_decisions(self, scope: tuple) -> list[dict]:
        return self._rows(f"SELECT * FROM report_decisions WHERE {self.SCOPE} ORDER BY id", scope)

    def notes(self, scope: tuple, question_id: str | None = None) -> list[dict]:
        if question_id:
            return self._rows(
                f"SELECT * FROM notes WHERE {self.SCOPE} AND question_id=? ORDER BY id",
                (*scope, question_id),
            )
        return self._rows(f"SELECT * FROM notes WHERE {self.SCOPE} ORDER BY id", scope)

    def last_decision_id(self, scope: tuple) -> int:
        rows = self._rows(f"SELECT MAX(id) AS m FROM decisions WHERE {self.SCOPE}", scope)
        return rows[0]["m"] or 0

    def last_anchor(self, stream: str) -> dict | None:
        rows = self._rows(
            "SELECT * FROM audit_anchors WHERE run_id=? ORDER BY id DESC LIMIT 1", (stream,)
        )
        return rows[0] if rows else None

    # writes (append only)
    def add_decision(self, row: dict) -> dict:
        return self._insert("decisions", row)

    def add_report_decision(self, row: dict) -> dict:
        return self._insert("report_decisions", row)

    def add_note(self, row: dict) -> dict:
        return self._insert("notes", row)

    def add_anchor(self, run_id: str, seq: int, digest: str) -> None:
        self._insert("audit_anchors", {"run_id": run_id, "seq": seq, "hash": digest})


@dataclass
class Condition:
    label: str
    ok: bool
    detail: str = ""


@dataclass
class ReportStatus:
    state: str  # draft | in_review | approved | rejected | further_investigation
    current: dict | None  # the report decision in force, if any
    superseded: list[dict]
    no_questions: bool = False

    @property
    def label(self) -> str:
        if self.state == "approved" and self.no_questions:
            return NO_QUESTION_LABEL
        return REPORT_STATES[self.state][0]

    @property
    def tone(self) -> str:
        return REPORT_STATES[self.state][1]

    @property
    def decided(self) -> bool:
        return self.current is not None


def signal_groups(run: RunView) -> dict[str, list]:
    """Screening result for a run: flagged, not flagged, and not computable (with missing inputs).

    Not flagged means the rule was evaluated and not met; not computable means an input was
    missing, so the rule could not be evaluated at all."""
    groups: dict[str, list] = {"triggered": [], "not_triggered": [], "unavailable": []}
    for name in run.signal_order:
        sig = run.signals[name]
        status = sig.get("status")
        if status == "unavailable":
            groups["unavailable"].append((name, list(sig.get("missing") or [])))
        elif status in groups:
            groups[status].append(name)
    return groups


def has_candidates(question: dict) -> bool:
    return bool(p.split_cards(question)["candidates"])


def _clean(text: str | None) -> str:
    return (text or "").strip()


def _text_problems(field: str, text: str) -> list[str]:
    problems = []
    if len(text) > MAX_TEXT:
        problems.append(f"{field} is longer than {MAX_TEXT} characters.")
    if sensitive.scan(field, text):
        problems.append(
            f"{field} looks like it contains a credential, e-mail address or local file path. "
            "Remove it; reviews must not store sensitive data."
        )
    return problems


def _reviewer_problems(reviewer: str) -> list[str]:
    if not reviewer:
        return ["Enter the reviewer name."]
    if len(reviewer) > 80:
        return ["Reviewer name is longer than 80 characters."]
    return _text_problems("Reviewer name", reviewer)


def validate_decision(
    question: dict, decision: str | None, note: str, reviewer: str, candidates_acknowledged: bool
) -> list[str]:
    problems = []
    if decision not in DECISIONS:
        problems.append("Choose a decision: Approve, Reject or Further Investigation Required.")
    if decision in NOTE_REQUIRED and not note:
        problems.append(f"Notes are required for {DECISIONS[decision]}.")
    if has_candidates(question) and not candidates_acknowledged:
        problems.append("Confirm that you read why the candidate evidence was not authorized.")
    problems += _reviewer_problems(reviewer)
    problems += _text_problems("Notes", note)
    return problems


class ReviewService:
    """Review actions on one run: validated, stored, then written to the audit log."""

    def __init__(
        self,
        run: RunView,
        store: ReviewStore | None = None,
        audit: AuditLog | None = None,
        runtime: str = "",
        source: str = "demo",
        identity: Identity | None = None,
        blocked: str | None = None,
        root: Path | None = None,
    ):
        if source not in SOURCES:
            raise ValueError(f"Unknown source {source!r}")
        self.run = run
        self.run_id = run.run_id
        self.source = source
        self.identity = identity or LOCAL
        self.blocked = blocked  # e.g. a failed Live run: it can be reviewed, never approved
        self.scope = (self.run_id, source, self.identity.user_id)
        self.store = store or ReviewStore()
        self.audit = audit or AuditLog(
            self.run_id,
            (root or var_dir()) / "audit" / source / safe_name(self.run_id),
            runtime=runtime,
            anchors=self.store,
            stream=f"{source}/{self.run_id}/{self.identity.key}",
            filename=f"{self.identity.key}.jsonl",
            workspace=self.identity.key,
            identity_verified=self.identity.verified,
        )

    # state
    def question_ids(self) -> list[str]:
        return [q["question_id"] for q in self.run.questions]

    def decisions(self) -> dict[str, dict]:
        return self.store.current_decisions(self.scope)

    def report_status(self) -> ReportStatus:
        history = self.store.report_decisions(self.scope)
        last_decision = self.store.last_decision_id(self.scope)
        current = history[-1] if history else None
        if current and current["based_on_decision_id"] < last_decision:
            current = None
        superseded = [r for r in history if r is not current]
        if current:
            state = REPORT_DECISION_STATE[current["decision"]]
        else:
            state = "in_review" if last_decision else "draft"
        return ReportStatus(state, current, superseded, no_questions=self.zero_questions)

    @property
    def zero_questions(self) -> bool:
        return not self.run.questions

    def conditions(self) -> list[Condition]:
        """Report Approval Gate (plan 3.4, design 13.2).

        Reviewer name and the approval statement are checked when the decision is submitted."""
        if self.zero_questions:
            g = signal_groups(self.run)
            return [
                Condition(
                    "No investigation question was selected",
                    not g["triggered"],
                    f"{len(g['not_triggered'])} not flagged · {len(g['unavailable'])} not "
                    "computable",
                ),
                Condition(
                    "Signals that could not be computed are acknowledged (checked on submit)",
                    True,
                    ", ".join(n for n, _ in g["unavailable"]) or "None",
                ),
            ]
        decisions = self.decisions()
        ids = self.question_ids()
        decided = [q for q in ids if q in decisions]
        approved = [q for q in ids if decisions.get(q, {}).get("decision") == "approve"]
        need_ack = [q["question_id"] for q in self.run.questions if has_candidates(q)]
        acked = [q for q in need_ack if decisions.get(q, {}).get("candidates_acknowledged")]
        missing_notes = [
            q for q, d in decisions.items() if d["decision"] in NOTE_REQUIRED and not d["note"]
        ]
        stale = [q for q, d in decisions.items() if d["report_sha256"] != self.run.report_sha256]
        return [
            Condition(
                "Every question has a decision",
                len(decided) == len(ids),
                f"{len(decided)}/{len(ids)} decided",
            ),
            Condition(
                "Every question is approved (required to approve the report)",
                len(approved) == len(ids),
                f"{len(approved)}/{len(ids)} approved",
            ),
            Condition(
                "Rejection reasons of unauthorized candidate evidence were read",
                len(acked) == len(need_ack),
                f"{len(acked)}/{len(need_ack)} questions with candidates confirmed"
                if need_ack
                else "No question has unauthorized candidates",
            ),
            Condition(
                "Reject and Further Investigation decisions have notes",
                not missing_notes,
                ", ".join(missing_notes) or "All present",
            ),
            Condition(
                "Decisions were made on this exact saved report",
                not stale,
                ", ".join(stale) or f"report sha256 {self.run.report_sha256[:12]}",
            ),
        ]

    def allowed_report_decisions(self) -> dict[str, list[str]]:
        """Report decision -> reasons it is blocked (empty list = allowed)."""
        status = self.report_status()
        base = []
        if self.zero_questions:
            if status.decided:
                base.append(f"The report is already decided ({status.label}).")
            if signal_groups(self.run)["triggered"]:
                base.append("A signal was flagged but no question was selected.")
            return {"approve": list(base), "reject": list(base), "further_investigation": base}
        cond = {c.label: c for c in self.conditions()}
        if status.decided:
            base.append(
                f"The report is already decided ({status.label}). Change a question decision to "
                "reopen the review."
            )
        for label, c in cond.items():
            if not c.ok and not label.startswith("Every question is approved"):
                base.append(f"{label} ({c.detail}).")
        approve = list(base)
        c = cond["Every question is approved (required to approve the report)"]
        if not c.ok:
            approve.append(f"Every question must be approved ({c.detail}).")
        return {"approve": approve, "reject": list(base), "further_investigation": list(base)}

    # actions
    def save_decision(
        self,
        question_id: str,
        decision: str | None,
        note: str | None,
        reviewer: str | None,
        candidates_acknowledged: bool = False,
    ) -> dict:
        question = self.run.question(question_id)
        if not question:
            raise ReviewError([f"{question_id} is not a question of this run."])
        note, reviewer = _clean(note), _clean(reviewer)
        problems = validate_decision(question, decision, note, reviewer, candidates_acknowledged)
        if problems:
            raise ReviewError(problems)
        before = self.report_status()
        previous = self.decisions().get(question_id)
        row = self.store.add_decision(
            {
                "run_id": self.run_id,
                "source": self.source,
                "user_id": self.identity.user_id,
                "question_id": question_id,
                "decision": decision,
                "note": note,
                "reviewer": reviewer,
                "identity_verified": int(self.identity.verified),
                "candidates_acknowledged": int(bool(candidates_acknowledged)),
                "report_sha256": self.run.report_sha256,
                "created_at": now(),
            }
        )
        self.audit.append(
            "question.decision_saved",
            actor=reviewer,
            question_id=question_id,
            decision=decision,
            details={
                "decision_id": row["id"],
                "replaces_decision_id": previous["id"] if previous else None,
                "candidates_acknowledged": bool(candidates_acknowledged),
                **AuditLog.text_digest("note", note),
                "report_sha256": self.run.report_sha256,
            },
        )
        if before.current:
            self.audit.append(
                "report.decision_superseded",
                actor=reviewer,
                question_id=question_id,
                decision=before.current["decision"],
                details={
                    "report_decision_id": before.current["id"],
                    "superseded_by_decision_id": row["id"],
                },
            )
        row["superseded_report_decision"] = before.current
        return row

    def add_note(
        self, question_id: str, target: str, category: str, text: str | None, reviewer: str | None
    ) -> dict:
        text, reviewer = _clean(text), _clean(reviewer)
        problems = []
        if not self.run.question(question_id):
            problems.append(f"{question_id} is not a question of this run.")
        if target not in note_targets(self.run, question_id):
            problems.append("Choose what the note is about.")
        if category not in NOTE_CATEGORIES:
            problems.append("Choose Agree, Disagree or Needs follow-up.")
        if not text:
            problems.append("Write the note.")
        problems += _reviewer_problems(reviewer) + _text_problems("Note", text)
        if problems:
            raise ReviewError(problems)
        row = self.store.add_note(
            {
                "run_id": self.run_id,
                "source": self.source,
                "user_id": self.identity.user_id,
                "question_id": question_id,
                "target": target,
                "category": category,
                "text": text,
                "reviewer": reviewer,
                "identity_verified": int(self.identity.verified),
                "report_sha256": self.run.report_sha256,
                "created_at": now(),
            }
        )
        self.audit.append(
            "note.added",
            actor=reviewer,
            question_id=question_id,
            details={
                "note_id": row["id"],
                "target": target,
                "category": category,
                **AuditLog.text_digest("text", text),
            },
        )
        return row

    def decide_report(
        self,
        decision: str | None,
        reviewer: str | None,
        note: str | None = "",
        statement_confirmed: bool = False,
        acknowledged_signals: list[str] | None = None,
    ) -> dict:
        note, reviewer = _clean(note), _clean(reviewer)
        if decision not in DECISIONS:
            raise ReviewError(["Choose a report decision."])
        problems = list(self.allowed_report_decisions()[decision])
        acknowledged: list[str] = []
        unavailable = [n for n, _ in signal_groups(self.run)["unavailable"]]
        if self.zero_questions:
            acknowledged = [n for n in unavailable if n in set(acknowledged_signals or [])]
            if decision == "approve" and len(acknowledged) < len(unavailable):
                missing = [n for n in unavailable if n not in acknowledged]
                problems.append(
                    "Acknowledge each signal that could not be computed: " + ", ".join(missing)
                )
        if decision == "approve" and not statement_confirmed:
            problems.append(
                "Confirm the no-question statement."
                if self.zero_questions
                else "Confirm the approval statement."
            )
        if decision in NOTE_REQUIRED and not note:
            problems.append(f"Notes are required for {DECISIONS[decision]}.")
        problems += _reviewer_problems(reviewer) + _text_problems("Notes", note)
        if problems:
            raise ReviewError(problems)
        row = self.store.add_report_decision(
            {
                "run_id": self.run_id,
                "source": self.source,
                "user_id": self.identity.user_id,
                "decision": decision,
                "note": note,
                "reviewer": reviewer,
                "identity_verified": int(self.identity.verified),
                "statement_confirmed": int(bool(statement_confirmed)),
                "acknowledged_signals": ",".join(acknowledged),
                "based_on_decision_id": self.store.last_decision_id(self.scope),
                "report_sha256": self.run.report_sha256,
                "created_at": now(),
            }
        )
        self.audit.append(
            "report.decision_saved",
            actor=reviewer,
            decision=decision,
            details={
                "report_decision_id": row["id"],
                "based_on_decision_id": row["based_on_decision_id"],
                "statement_confirmed": bool(statement_confirmed),
                **(
                    {
                        "no_question_report": True,
                        "statement": "no_question",
                        "unavailable_signals_acknowledged": acknowledged,
                        "signals_not_flagged": signal_groups(self.run)["not_triggered"],
                    }
                    if self.zero_questions
                    else {}
                ),
                **AuditLog.text_digest("note", note),
                "report_sha256": self.run.report_sha256,
            },
        )
        return row

    def record(self, event: str, actor: str | None = None, **details) -> None:
        """View and download events."""
        self.audit.append(event, actor=_clean(actor) or None, details=details)


def note_targets(run: RunView, question_id: str) -> dict[str, str]:
    """What a note can refer to: the question, an authorized explanation or a candidate."""
    q = run.question(question_id) or {}
    targets = {"question": "The whole question"}
    for i, e in enumerate(q.get("authorized_explanations") or [], 1):
        claim = (e.get("claim") or {}).get("claim") or ""
        targets[f"explanation:{i}"] = f"Explanation {i}: {claim[:70]}"
    for card in p.split_cards(q)["candidates"]:
        targets[f"candidate:{card.get('id')}"] = f"Candidate {card.get('id')} (not authorized)"
    return targets
