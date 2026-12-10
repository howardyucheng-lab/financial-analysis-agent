"""Append-only, tamper-evident audit trail with a hash chain (JSONL).

Tamper-evident, not tamper-proof: changes are detected, not prevented. Someone who can write both
the JSONL file and reviews.sqlite can rewrite the chain and its anchor consistently.

Each line is one event: seq, time, run_id, runtime, event, actor, identity_verified, question_id,
decision, details, prev_hash, hash. hash = sha256 of the canonical JSON of the event without
"hash"; prev_hash links to the previous line. verify() recomputes the chain, so editing, inserting
or deleting a line in the middle fails. The newest seq and hash are also written to an append-only
table in reviews.sqlite (the anchor), so removing lines from the end fails as well.

Free text (notes) is not copied into the log: only its length and sha256. Nothing sensitive
(API keys, SEC contact details, model inputs) is ever written; details are scanned before writing.
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from . import sensitive

GENESIS = "0" * 64
_LOCK = threading.Lock()


class Anchors(Protocol):
    def last_anchor(self, run_id: str) -> dict | None: ...
    def add_anchor(self, run_id: str, seq: int, digest: str) -> None: ...


def canonical(record: dict) -> bytes:
    return json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8"
    )


def event_hash(record: dict) -> str:
    return hashlib.sha256(canonical({k: v for k, v in record.items() if k != "hash"})).hexdigest()


def safe_name(run_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", run_id) or "run"


class AuditError(RuntimeError):
    pass


class AuditLog:
    def __init__(
        self,
        run_id: str,
        directory: Path,
        runtime: str = "",
        anchors: Anchors | None = None,
        stream: str | None = None,
        filename: str | None = None,
        workspace: str | None = None,
        identity_verified: bool = False,
    ):
        self.run_id = run_id
        self.runtime = runtime
        self.anchors = anchors
        self.stream = stream or run_id  # anchor key: one hash chain per stream
        self.workspace = workspace
        self.identity_verified = identity_verified
        self.path = Path(directory) / (filename or f"{safe_name(run_id)}.jsonl")

    @staticmethod
    def text_digest(field: str, text: str) -> dict:
        return {
            f"{field}_chars": len(text or ""),
            f"{field}_sha256": hashlib.sha256((text or "").encode("utf-8")).hexdigest()
            if text
            else None,
        }

    def events(self) -> list[dict]:
        if not self.path.is_file():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]

    def append(
        self,
        event: str,
        actor: str | None = None,
        question_id: str | None = None,
        decision: str | None = None,
        details: dict | None = None,
    ) -> dict:
        details = details or {}
        hits = sensitive.scan("audit event", json.dumps([actor, details], ensure_ascii=False))
        if hits:
            raise AuditError("Refused to write sensitive content to the audit trail.")
        with _LOCK:
            ok, problems = self.verify()
            if not ok:
                raise AuditError("Audit trail failed verification; not appending: " + problems[0])
            events = self.events()
            record = {
                "seq": len(events) + 1,
                "time": datetime.now(UTC).isoformat(timespec="microseconds"),
                "run_id": self.run_id,
                "runtime": self.runtime,
                "event": event,
                "actor": actor,
                "workspace": self.workspace,
                "identity_verified": self.identity_verified,
                "question_id": question_id,
                "decision": decision,
                "details": details,
                "prev_hash": events[-1]["hash"] if events else GENESIS,
            }
            record["hash"] = event_hash(record)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            if self.anchors:
                self.anchors.add_anchor(self.stream, record["seq"], record["hash"])
        return record

    def verify(self) -> tuple[bool, list[str]]:
        problems: list[str] = []
        try:
            events = self.events()
        except ValueError:
            return False, ["A line is not valid JSON."]
        prev = GENESIS
        for i, e in enumerate(events, 1):
            if e.get("seq") != i:
                problems.append(f"Event {i}: sequence number is {e.get('seq')}, expected {i}.")
            if e.get("prev_hash") != prev:
                problems.append(f"Event {i}: link to the previous event is broken.")
            if event_hash(e) != e.get("hash"):
                problems.append(f"Event {i}: content does not match its hash.")
            if e.get("run_id") != self.run_id:
                problems.append(f"Event {i}: belongs to another run.")
            prev = e.get("hash")
        anchor = self.anchors.last_anchor(self.stream) if self.anchors else None
        if anchor:
            last = events[-1] if events else None
            if not last or last.get("seq") != anchor["seq"] or last.get("hash") != anchor["hash"]:
                problems.append(
                    f"The log ends before event {anchor['seq']} recorded in the review database "
                    "(events were removed from the end)."
                )
        elif self.anchors and events:
            problems.append("The review database has no record of this audit trail.")
        return not problems, problems
