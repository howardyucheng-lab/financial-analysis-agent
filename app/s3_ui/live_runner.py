"""Controlled Live Analysis: checks before a run, budget, one run at a time, status after.

Cost controls (USD)
- Estimate: shown before a run, from the saved E2E runs (catalog summaries). Only a guide.
- Per-run hard limit (default 0.27): enforced inside the run by the engine's spending gate
  (see live_entry.py). A model request is sent only if the money already committed plus a
  conservative worst-case reservation for that request stays within the limit. Unknown usage is
  charged at the reserved amount. The hard limit therefore relies on the engine's price table and
  covers OpenAI requests only (SEC requests are free).
- Daily limit (default 1.00): a run starts only if the full per-run limit is still available
  today (UTC). The per-run limit is reserved at start and replaced by the actual ledger total at
  the end.

Other controls: Live must be turned on by the operator (S3_LIVE_ENABLED=1), the runtime check
must pass, an operator access code is required, one Live run at a time (lock file), the same
ticker and questions cannot be resubmitted within 10 minutes, and each run has a time limit
after which the whole process tree is stopped.

Isolation: Live runs, their ledgers, logs and status live only under var/runs/<run_id>/ and their
run ids start with "live-"; Cached Demo data under app/demo-data/ is never written. Reviews are
stored with source "live" (see review.py).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import signal
import sqlite3
import subprocess
import sys
import threading
import time
from contextlib import closing
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path

from . import access, run_store
from . import presentation as p
from .audit import AuditLog
from .filings import LATEST, FilingPlan, check_plan, verify_output
from .live_entry import BUDGET_STOP_EXIT, ROOT, nanos
from .review import ReviewStore, var_dir

STATES = {
    "running": ("Running", "data"),
    "succeeded": ("Succeeded", "success"),
    "failed": ("Failed", "error"),
    "timeout": ("Timed out", "error"),
    "budget_exceeded": ("Stopped at budget limit", "warning"),
    "interrupted": ("Interrupted (server restarted)", "error"),
}
FINAL = set(STATES) - {"running"}
TICKER = re.compile(r"[A-Z][A-Z0-9.-]{0,9}")


def now() -> datetime:
    return datetime.now(UTC)


def iso(t: datetime) -> str:
    return t.isoformat(timespec="seconds")


@dataclass
class LiveConfig:
    enabled: bool = False
    access_code_sha256: str = ""
    per_run_usd: float = 0.27  # the highest need of the saved runs is 0.262 (second review on)
    daily_usd: float = 1.00
    monthly_usd: float = 5.00
    timeout_s: int = 1200
    duplicate_window_s: int = 600
    engine: str = "real"  # "real" | "mock"

    @classmethod
    def from_env(cls) -> LiveConfig:
        env = os.environ
        return cls(
            enabled=env.get("S3_LIVE_ENABLED") == "1",
            access_code_sha256=env.get("S3_LIVE_ACCESS_CODE_SHA256", "").strip().lower(),
            per_run_usd=float(env.get("S3_LIVE_PER_RUN_USD", cls.per_run_usd)),
            daily_usd=float(env.get("S3_LIVE_DAILY_USD", "1.00")),
            monthly_usd=float(env.get("S3_LIVE_MONTHLY_USD", "5.00")),
            timeout_s=int(env.get("S3_LIVE_TIMEOUT_S", "1200")),
            duplicate_window_s=int(env.get("S3_LIVE_DUPLICATE_WINDOW_S", "600")),
            engine="mock" if env.get("S3_LIVE_ENGINE") == "mock" else "real",
        )


class LiveError(RuntimeError):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def runs_dir(base: Path | None = None) -> Path:
    return (base or var_dir()) / "runs"


def run_folder(run_id: str, base: Path | None = None) -> Path:
    if not re.fullmatch(r"live-[A-Z0-9.-]+-\d{8}T\d{6}Z-[0-9a-f]{6}", run_id):
        raise ValueError("not a Live run id")
    return runs_dir(base) / run_id


def _retry(action, seconds: float):
    """Windows refuses to replace a file that another thread is reading, and to open one that is
    being replaced. Both last for milliseconds, so try again; a lasting refusal is still raised."""
    deadline = time.monotonic() + seconds
    while True:
        try:
            return action()
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.01)


def write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _retry(lambda: os.replace(tmp, path), 5)  # a lost final state would leave the run "running"


def read_json(path: Path) -> dict:
    return json.loads(_retry(lambda: path.read_text(encoding="utf-8"), 1))


def ledger_summary(path: Path) -> dict:
    """Totals from the engine ledger (integer nanodollars), read while a run is in progress."""
    if not path.is_file():
        return {"calls": 0, "charged_usd": 0.0, "in_flight_usd": 0.0, "committed_usd": 0.0}
    with closing(sqlite3.connect(path, timeout=10)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='calls'").fetchone():
            return {"calls": 0, "charged_usd": 0.0, "in_flight_usd": 0.0, "committed_usd": 0.0}
        calls, charged, flight, committed = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(charged),0),"
            " COALESCE(SUM(CASE WHEN charged IS NULL THEN reserved ELSE 0 END),0),"
            " COALESCE(SUM(COALESCE(charged,reserved)),0) FROM calls"
        ).fetchone()
    return {
        "calls": calls,
        "charged_usd": charged / 1e9,
        "in_flight_usd": flight / 1e9,
        "committed_usd": committed / 1e9,
    }


def estimate() -> dict:
    """Cost guide from the saved runs; NOT a limit."""
    usd = sorted(
        e["summary"]["usd"]
        for e in run_store.load_catalog()
        if (e.get("summary") or {}).get("usd") is not None and not e.get("archived")
    )
    return {
        "basis": f"{len(usd)} saved runs of the version now online (Cached Demo)",
        "min_usd": usd[0] if usd else None,
        "max_usd": usd[-1] if usd else None,
    }


class BudgetBook:
    """Daily budget across Live runs: var/budget.sqlite."""

    def __init__(self, path: Path | None = None):
        self.path = path or var_dir() / "budget.sqlite"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, day TEXT NOT NULL,"
                " user_id TEXT NOT NULL, reserved INTEGER NOT NULL, charged INTEGER,"
                " status TEXT NOT NULL, created_at TEXT NOT NULL, finished_at TEXT)"
            )

    def committed(self, day: str) -> int:
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            return db.execute(
                "SELECT COALESCE(SUM(COALESCE(charged,reserved)),0) FROM runs WHERE day=?", (day,)
            ).fetchone()[0]

    def committed_month(self, month: str) -> int:
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            return db.execute(
                "SELECT COALESCE(SUM(COALESCE(charged,reserved)),0) FROM runs WHERE day LIKE ?",
                (month + "%",),
            ).fetchone()[0]

    def reserve(
        self, run_id: str, user_id: str, amount: int, daily: int, monthly: int | None = None
    ) -> None:
        day = now().date().isoformat()
        with closing(sqlite3.connect(self.path, timeout=10, isolation_level=None)) as db:
            db.execute("BEGIN IMMEDIATE")
            used = db.execute(
                "SELECT COALESCE(SUM(COALESCE(charged,reserved)),0) FROM runs WHERE day=?", (day,)
            ).fetchone()[0]
            if used + amount > daily:
                db.execute("ROLLBACK")
                raise LiveError([insufficient_text(daily - used, amount)])
            if monthly is not None:
                month_used = db.execute(
                    "SELECT COALESCE(SUM(COALESCE(charged,reserved)),0) FROM runs WHERE day LIKE ?",
                    (day[:7] + "%",),
                ).fetchone()[0]
                if month_used + amount > monthly:
                    db.execute("ROLLBACK")
                    raise LiveError([monthly_text(monthly - month_used, amount)])
            db.execute(
                "INSERT INTO runs VALUES (?,?,?,?,NULL,'running',?,NULL)",
                (run_id, day, user_id, amount, iso(now())),
            )
            db.execute("COMMIT")

    def settle(self, run_id: str, charged: int, status: str) -> None:
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute(
                "UPDATE runs SET charged=?, status=?, finished_at=? WHERE run_id=?",
                (charged, status, iso(now()), run_id),
            )


def insufficient_text(remaining: int, needed: int) -> str:
    return (
        f"Budget insufficient: USD {max(remaining, 0) / 1e9:.4f} of today's Live budget is left, "
        f"and a run needs its full per-run limit (USD {needed / 1e9:.2f}) available."
    )


def monthly_text(remaining: int, needed: int) -> str:
    return (
        f"Monthly Live budget reached: USD {max(remaining, 0) / 1e9:.4f} is left this month, "
        f"and a run needs its full per-run limit (USD {needed / 1e9:.2f}) available."
    )


def kill_tree(proc: subprocess.Popen) -> None:
    """Stop the run and every process it started (the one-click starts a graph child)."""
    if proc.poll() is not None and os.name != "nt":
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, check=False
        )
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()


def engine_command(
    cfg: LiveConfig, ledger: Path, output: Path, ticker: str, questions, filing: dict | None = None
) -> list:
    """Latest filing: the one-click entry. Specified filing: the engine's graph entry, with the
    arguments the one-click would build (filings.FilingPlan.graph_args)."""
    script = "mock_engine.py" if cfg.engine == "mock" else "live_entry.py"
    head = [
        sys.executable,
        str(Path(__file__).resolve().parent / script),
        "--ledger",
        str(ledger),
        "--limit-usd",
        repr(cfg.per_run_usd),
        "--stage",
        "workbench-live",
    ]
    if filing:
        cmd = [*head, "graph", *FilingPlan.from_dict(filing).graph_args(), "--output", str(output)]
        if questions:
            cmd += ["--questions", *questions]
        return cmd
    cmd = [
        sys.executable,
        str(Path(__file__).resolve().parent / script),
        "--ledger",
        str(ledger),
        "--limit-usd",
        repr(cfg.per_run_usd),
        "--stage",
        "workbench-live",
        "one-click",
        ticker,
        "--output",
        str(output),
    ]
    if questions:
        cmd += ["--questions", *questions]
    return cmd


@dataclass
class Request:
    ticker: str
    questions: list[str] = field(default_factory=list)
    filing: dict | None = None  # filings.FilingPlan.to_dict(); None = latest annual filing

    @property
    def fingerprint(self) -> str:
        period = (self.filing or {}).get("current", {}).get("report_date") or LATEST
        return f"{self.ticker}|{','.join(sorted(self.questions)) or 'auto'}|{period}"


class LiveRunner:
    """One per server process. Status is kept on disk, so any session can read it."""

    def __init__(self, cfg: LiveConfig | None = None, runtime: str = ""):
        self.cfg = cfg or LiveConfig.from_env()
        self.runtime = runtime
        self.var = var_dir()  # fixed at start: watcher threads never re-read the environment
        self.lock_path = self.var / "live.lock"
        self.budget = BudgetBook(self.var / "budget.sqlite")
        self.store = ReviewStore(self.var / "reviews.sqlite")
        self.audit = AuditLog(
            "live-operations",
            self.var / "audit" / "live",
            runtime=runtime,
            anchors=self.store,
            stream="live/operations",
            filename="_operations.jsonl",
        )
        self._threads: dict[str, threading.Thread] = {}

    def folder(self, run_id: str) -> Path:
        return run_folder(run_id, self.var)

    # reading
    def status(self, run_id: str) -> dict:
        path = self.folder(run_id) / "status.json"
        data = read_json(path)
        if data["state"] == "running":
            data["ledger"] = ledger_summary(self.folder(run_id) / "ledger.sqlite")
            started = datetime.fromisoformat(data["started_at"])
            data["elapsed_s"] = int((now() - started).total_seconds())
            orphan = run_id not in self._threads and (data["elapsed_s"] > self.cfg.timeout_s + 300)
            if orphan:  # the server stopped while this run was in progress
                data = self._finish(run_id, data, "interrupted", None, "Server restarted.")
        return data

    def runs(self) -> list[dict]:
        if not runs_dir(self.var).is_dir():
            return []
        out = []
        for folder in sorted(runs_dir(self.var).iterdir(), reverse=True):
            if (folder / "status.json").is_file():
                try:
                    out.append(self.status(folder.name))
                except (ValueError, OSError):
                    continue
        return out

    # what the UI may show: every visitor sees Live history, but never who started a run
    def public_runs(self) -> list[dict]:
        return [public(r) for r in self.runs()]

    def listed_runs(self, opened: str | None = None) -> list[dict]:
        """The runs for the selector and the history: not the ones made before V1.2, whose first
        model was gpt-5.4-mini. Those stay on disk and open by link (`opened` is then listed)."""
        return [r for r in self.public_runs() if r["run_id"] == opened or self._current(r)]

    def _current(self, status: dict) -> bool:
        if status.get("engine") == "mock":  # a copied result; only where the mock engine is used
            return self.cfg.engine == "mock"
        if status["state"] == "running" or status.get("runtime") == self.runtime:
            return True
        return _first_model_recorded(str(self.folder(status["run_id"]) / "output"))

    def public_status(self, run_id: str) -> dict:
        return public(self.status(run_id))

    def public_active(self) -> dict | None:
        return public(self.active())

    def active(self) -> dict | None:
        if not self.lock_path.is_file():
            return None
        try:
            lock = json.loads(self.lock_path.read_text(encoding="utf-8"))
            status = self.status(lock["run_id"])
        except (ValueError, OSError, KeyError):
            self.lock_path.unlink(missing_ok=True)
            return None
        if status["state"] != "running":
            self.lock_path.unlink(missing_ok=True)
            return None
        return status

    def preflight(
        self,
        request: Request,
        access_code: str | None,
        user_id: str | None,
        runtime_ok: bool,
        unlocked: bool = False,
    ) -> list[str]:
        cfg, problems = self.cfg, []
        if not cfg.enabled:
            problems.append("Live Analysis is turned off by the operator (S3_LIVE_ENABLED).")
        if not runtime_ok:
            problems.append("The engine runtime check failed, so Live Analysis is disabled.")
        if not user_id:
            problems.append("Enter your reviewer name first (it is recorded as the operator).")
        if access.configured():  # public deployment: a password-unlocked session, checked here
            if not unlocked:
                problems.append("Unlock with the access password first (sidebar).")
        elif not cfg.access_code_sha256:
            problems.append("No operator access code is configured on this server.")
        elif not access_code or not hmac.compare_digest(
            hashlib.sha256(access_code.encode("utf-8")).hexdigest(), cfg.access_code_sha256
        ):
            problems.append("The access code is not correct.")
        if not TICKER.fullmatch(request.ticker):
            problems.append("Enter a ticker of 1-10 capital letters, digits, '.' or '-'.")
        if request.filing:
            try:
                plan = FilingPlan.from_dict(request.filing)
            except (KeyError, TypeError):
                problems.append("The selected filing is incomplete. Look up the filings again.")
            else:
                if plan.ticker != request.ticker:
                    problems.append(
                        f"The selected filing belongs to {plan.ticker}, not {request.ticker}. "
                        "Look up the filings again."
                    )
                problems += check_plan(plan)
        unknown = [q for q in request.questions if q not in p.question_meta()["questions"]]
        if unknown:
            problems.append(f"Unknown question IDs: {', '.join(unknown)}.")
        active = self.active()
        if active:
            problems.append(
                f"Another Live run is in progress ({active['run_id']}); one run at a time."
            )
        for run in self.runs():
            started = datetime.fromisoformat(run["started_at"])
            recent = (now() - started).total_seconds() < cfg.duplicate_window_s
            if recent and run["request"]["fingerprint"] == request.fingerprint:
                problems.append(
                    f"The same request was submitted at {run['started_at']} ({run['run_id']}). "
                    f"Open that run, or wait {cfg.duplicate_window_s // 60} minutes."
                )
                break
        day = now().date().isoformat()
        remaining = nanos(cfg.daily_usd) - self.budget.committed(day)
        if remaining < nanos(cfg.per_run_usd):
            problems.append(insufficient_text(remaining, nanos(cfg.per_run_usd)))
        month_left = nanos(cfg.monthly_usd) - self.budget.committed_month(day[:7])
        if month_left < nanos(cfg.per_run_usd):
            problems.append(monthly_text(month_left, nanos(cfg.per_run_usd)))
        return problems

    # running
    def start(
        self,
        request: Request,
        access_code: str | None,
        user_id: str | None,
        operator: str | None,
        runtime_ok: bool,
        unlocked: bool = False,
    ) -> str:
        problems = self.preflight(request, access_code, user_id, runtime_ok, unlocked)
        if problems:
            # a refused ticker can be any typed text (an address, thousands of characters)
            ticker = request.ticker if TICKER.fullmatch(request.ticker) else "(not valid)"
            self.audit.append(
                "live.run_refused",
                actor=operator,
                details={"ticker": ticker, "reasons": problems[:6]},
            )
            raise LiveError(problems)
        stamp = now().strftime("%Y%m%dT%H%M%SZ")
        run_id = f"live-{request.ticker}-{stamp}-{secrets.token_hex(3)}"
        folder = self.folder(run_id)
        try:
            fd = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise LiveError(["Another Live run started a moment ago; one run at a time."]) from None
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"run_id": run_id, "started_at": iso(now())}, fh)
        try:
            self.budget.reserve(
                run_id,
                user_id,
                nanos(self.cfg.per_run_usd),
                nanos(self.cfg.daily_usd),
                nanos(self.cfg.monthly_usd),
            )
        except LiveError:
            self.lock_path.unlink(missing_ok=True)
            raise
        folder.mkdir(parents=True)
        output = folder / "output"
        status = {
            "run_id": run_id,
            "state": "running",
            "engine": self.cfg.engine,
            "request": {**asdict(request), "fingerprint": request.fingerprint},
            "operator": operator,
            "user_id": user_id,
            "runtime": self.runtime,
            "per_run_limit_usd": self.cfg.per_run_usd,
            "timeout_s": self.cfg.timeout_s,
            "started_at": iso(now()),
            "finished_at": None,
            "exit_code": None,
            "message": None,
            "ledger": ledger_summary(folder / "ledger.sqlite"),
        }
        write_json(folder / "status.json", status)
        cmd = engine_command(self.cfg, folder / "ledger.sqlite", output, *asdict(request).values())
        log = (folder / "engine.log").open("w", encoding="utf-8")
        kwargs = {"start_new_session": True} if os.name != "nt" else {}
        proc = subprocess.Popen(
            cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kwargs
        )
        self.audit.append(
            "live.run_started",
            actor=operator,
            details={
                "run_id": run_id,
                "ticker": request.ticker,
                "questions": request.questions or "auto",
                "filing": _filing_audit(request.filing),
                "engine": self.cfg.engine,
                "per_run_limit_usd": self.cfg.per_run_usd,
                "timeout_s": self.cfg.timeout_s,
            },
        )
        thread = threading.Thread(
            target=self._watch, args=(run_id, proc, log), daemon=True, name=run_id
        )
        self._threads[run_id] = thread
        thread.start()
        return run_id

    def _watch(self, run_id: str, proc: subprocess.Popen, log) -> None:
        state, message = None, None
        try:
            code = proc.wait(timeout=self.cfg.timeout_s)
        except subprocess.TimeoutExpired:
            kill_tree(proc)
            code, state = proc.returncode, "timeout"
            message = f"Stopped after the {self.cfg.timeout_s} s time limit."
        finally:
            log.close()
        output = self.folder(run_id) / "output"
        if state is None:
            if code == BUDGET_STOP_EXIT:
                state = "budget_exceeded"
                message = (
                    "The spending gate refused a model request that could have passed the "
                    f"USD {self.cfg.per_run_usd:.2f} per-run limit. Outputs so far are kept."
                )
            elif code == 0 and (output / "composer/investigation-report.json").is_file():
                state = "succeeded"
                state, message = self._check_filing(run_id, output, state, message)
            elif code == 0:
                state, message = "failed", "The engine finished without writing a report."
            else:
                state, message = "failed", f"The engine stopped with exit code {code}."
                if any("SEC download failed after" in x for x in self.log_tail(run_id, 80)):
                    message = (
                        "The SEC website did not answer after several attempts. This is usually "
                        "temporary: please start the analysis again later."
                    )
        data = read_json(self.folder(run_id) / "status.json")
        self._finish(run_id, data, state, code, message)
        self._threads.pop(run_id, None)

    def _check_filing(self, run_id: str, output: Path, state: str, message):
        """A specified filing: confirm the engine analysed exactly the selected filing."""
        path = self.folder(run_id) / "status.json"
        data = read_json(path)
        plan = data["request"].get("filing")
        if not plan:
            return state, message
        if self.cfg.engine == "mock":
            check = {"ok": None, "checks": [], "note": "MOCK: output copied from Cached Demo; "
                     "the filing check applies to real runs only."}  # fmt: skip
        else:
            check = verify_output(plan, output)
        data["filing_check"] = check
        write_json(path, data)
        if check["ok"] is False:
            bad = ", ".join(r["check"] for r in check["checks"] if not r["ok"])
            return "failed", f"The engine output does not match the selected filing ({bad})."
        return state, message

    def _finish(self, run_id, data, state, code, message) -> dict:
        folder = self.folder(run_id)
        ledger = ledger_summary(folder / "ledger.sqlite")
        data.update(
            state=state,
            exit_code=code,
            message=message,
            finished_at=iso(now()),
            ledger=ledger,
        )
        write_json(folder / "status.json", data)
        self.budget.settle(run_id, nanos(ledger["committed_usd"]), state)
        lock = self.lock_path
        try:
            if json.loads(lock.read_text(encoding="utf-8")).get("run_id") == run_id:
                lock.unlink()
        except (OSError, ValueError):
            pass
        self.audit.append(
            "live.run_finished",
            actor=data.get("operator"),
            details={
                "run_id": run_id,
                "state": state,
                "exit_code": code,
                "model_calls": ledger["calls"],
                "committed_usd": round(ledger["committed_usd"], 6),
                "seconds": int(
                    (now() - datetime.fromisoformat(data["started_at"])).total_seconds()
                ),
            },
        )
        return data

    def wait(self, run_id: str, timeout: float = 60) -> dict:
        """For tests and scripts: wait until the run has a final state."""
        deadline = time.monotonic() + timeout
        thread = self._threads.get(run_id)
        if thread:
            thread.join(timeout)
        while time.monotonic() < deadline:
            data = self.status(run_id)
            if data["state"] in FINAL:
                return data
            time.sleep(0.1)
        return self.status(run_id)

    def log_tail(self, run_id: str, lines: int = 20) -> list[str]:
        from .sensitive import scan

        path = self.folder(run_id) / "engine.log"
        if not path.is_file():
            return []
        tail = path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
        hidden = "[line hidden: matched a sensitive pattern]"
        return [hidden if scan("log", x) else x for x in tail]


def _filing_audit(filing: dict | None) -> dict | str:
    if not filing:
        return LATEST
    return {
        "cik": filing["cik"],
        "accession": filing["current"]["accession"],
        "period_end": filing["current"]["report_date"],
        "prior_accession": filing["prior"]["accession"],
        "prior_period_end": filing["prior"]["report_date"],
    }


def _seconds(status: dict) -> int | None:
    if not status.get("finished_at"):
        return status.get("elapsed_s")
    end = datetime.fromisoformat(status["finished_at"])
    return int((end - datetime.fromisoformat(status["started_at"])).total_seconds())


PRIVATE_FIELDS = ("operator", "user_id")  # kept in status.json and the audit trail only


def public(status: dict | None) -> dict | None:
    """A status without the operator's name or id, for anything rendered to a browser."""
    if status is None:
        return None
    return {k: v for k, v in status.items() if k not in PRIVATE_FIELDS}


@lru_cache(maxsize=512)  # a finished run does not change
def _first_model_recorded(output: str) -> bool:
    """True if a question names its first model. The engine saves it only when it was not Mini."""
    files = Path(output).glob("Q_*.json")
    return any('"first_model"' in f.read_text(encoding="utf-8", errors="ignore") for f in files)


def live_entry(status: dict) -> dict:
    """Catalog-like entry for a Live run, for the shared provenance and header code."""
    ledger = status.get("ledger") or {}
    mock = status.get("engine") == "mock"
    return {
        "run_id": status["run_id"],
        "ticker": status["request"]["ticker"],
        "company": status["request"]["ticker"],
        "role": "live_mock" if mock else "live",
        "runtime": status.get("runtime") or "",
        "source_experiment": f"var/runs/{status['run_id']}",
        "equivalence": (
            "MOCK engine: the result is a copy of a saved Cached Demo result. No analysis was "
            "performed and no API was called."
            if mock
            else "Live run on this Workbench, on the frozen runtime above."
        ),
        "note": f"State: {status['state']}. The operator is recorded on the server only.",
        "official_result": None,
        "summary": {
            "status": status["state"],
            "calls": ledger.get("calls"),
            "usd": ledger.get("committed_usd"),
            "seconds": _seconds(status),
        },
    }
