"""Administrator command line (V1.0.2). No web page, no login, no master PIN.

Run inside the container with Azure management access (the system owner's Azure role is the
authorisation), for example:

    az containerapp exec -g rg-s3-workbench -n s3-workbench \
        --command "python -m app.s3_ui.admin profiles"

Commands:
    profiles                      every profile: id, name, active, failed PINs in 24 h
    runs [--profile ID]           every Live run, including runs without a profile
    show-run RUN_ID               status, cost and the end of the engine log of one run
    budget                        the Live budget ledger (per-run reservations and charges)
    reviews [--profile ID]        UAT review records (decisions, report decisions, notes)
    verify-audit                  check every audit hash chain; reports the first inconsistency
    reset-pin PROFILE_ID          new random 6-digit PIN, shown once on this terminal
    deactivate PROFILE_ID         the profile can no longer be opened
    reactivate PROFILE_ID         open it again (clears failed PIN attempts)

Every command writes an admin event to var/audit/admin/_operations.jsonl (hash chained,
tamper-evident). The actor is --actor or S3_ADMIN_ACTOR: a self-entered label, not a verified
identity. PINs and passwords are never written to the audit trail.
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from . import live_runner, profiles
from .audit import AuditLog
from .review import ReviewStore, var_dir

ADMIN_STREAM = "admin/operations"
FIXED_STREAMS = {  # audit/<folder>/_operations.jsonl -> anchor stream
    "live": "live/operations",
    "profiles": "profiles/operations",
    "admin": ADMIN_STREAM,
}


def admin_log(var: Path) -> AuditLog:
    return AuditLog(
        "_admin",
        var / "audit" / "admin",
        anchors=ReviewStore(var / "reviews.sqlite"),
        stream=ADMIN_STREAM,
        filename="_operations.jsonl",
    )


def _rows(path: Path, sql: str, args: tuple = ()) -> list[dict]:
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path, timeout=10)) as db:
        db.row_factory = sqlite3.Row
        return [dict(r) for r in db.execute(sql, args).fetchall()]


def _print(rows: list[dict]) -> None:
    for row in rows:
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))
    print(f"({len(rows)} rows)")


# audit verification
def audit_files(var: Path) -> list[tuple[Path, Path]]:
    """(jsonl file, root whose reviews.sqlite holds its anchors) for var and var/uat."""
    out = []
    for root in (var, var / "uat"):
        base = root / "audit"
        if base.is_dir():
            out += [(f, root) for f in sorted(base.rglob("*.jsonl"))]
    return out


def chain_for(path: Path, root: Path) -> AuditLog | None:
    """Rebuild the AuditLog that wrote this file (run id and anchor stream)."""
    try:
        first = next(line for line in path.read_text(encoding="utf-8").splitlines() if line)
        run_id = json.loads(first)["run_id"]
    except (StopIteration, ValueError, KeyError):
        return None
    rel = path.relative_to(root / "audit").parts
    if len(rel) == 2 and rel[1] == "_operations.jsonl" and rel[0] in FIXED_STREAMS:
        stream = FIXED_STREAMS[rel[0]]
    elif len(rel) == 3:  # audit/<source>/<run>/<identity key>.jsonl (ReviewService)
        stream = f"{rel[0]}/{run_id}/{path.stem}"
    else:
        stream = None
    store = root / "reviews.sqlite"
    anchors = ReviewStore(store) if stream and store.is_file() else None
    return AuditLog(run_id, path.parent, anchors=anchors, stream=stream, filename=path.name)


def verify_all(var: Path) -> list[dict]:
    results = []
    for path, root in audit_files(var):
        chain = chain_for(path, root)
        if chain is None:
            ok, problems = False, ["The first line is not a readable audit event."]
        else:
            ok, problems = chain.verify()
        results.append(
            {
                "file": str(path.relative_to(var)),
                "ok": ok,
                "first_problem": problems[0] if problems else None,
                "anchored": bool(chain and chain.anchors),
            }
        )
    return results


# commands
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.s3_ui.admin")
    parser.add_argument("--actor", default=os.environ.get("S3_ADMIN_ACTOR", "azure-admin"))
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("profiles")
    sub.add_parser("runs").add_argument("--profile")
    sub.add_parser("show-run").add_argument("run_id")
    sub.add_parser("budget")
    sub.add_parser("reviews").add_argument("--profile")
    sub.add_parser("verify-audit")
    for name in ("reset-pin", "deactivate", "reactivate"):
        sub.add_parser(name).add_argument("profile_id")
    args = parser.parse_args(argv)

    var = var_dir()
    log = admin_log(var)
    store = profiles.ProfileStore(var / "profiles.sqlite")
    event = "admin." + args.cmd.replace("-", "_")
    target = getattr(args, "profile_id", None) or getattr(args, "profile", None)
    details: dict = {"profile_id": target} if target else {}
    code = 0
    try:
        if args.cmd == "profiles":
            rows = store.all()
            _print(rows)
            details = {"rows": len(rows)}
        elif args.cmd == "runs":
            runs = live_runner.LiveRunner().runs()
            if args.profile:
                runs = [r for r in runs if r.get("profile_id") == args.profile]
            rows = [
                {
                    "run_id": r["run_id"],
                    "state": r["state"],
                    "engine": r.get("engine"),
                    "ticker": r["request"]["ticker"],
                    "profile_id": r.get("profile_id") or "(no profile: legacy record)",
                    "operator": r.get("operator"),
                    "committed_usd": (r.get("ledger") or {}).get("committed_usd"),
                    "started_at": r.get("started_at"),
                    "message": r.get("message"),
                }
                for r in runs
            ]
            _print(rows)
            details = {"rows": len(rows), "profile_id": args.profile}
        elif args.cmd == "show-run":
            runner = live_runner.LiveRunner()
            status = runner.open(args.run_id, None)
            print(json.dumps(status, ensure_ascii=False, indent=2, sort_keys=True))
            log_path = runner.folder(args.run_id) / "engine.log"
            if log_path.is_file():
                print("--- engine.log (last 30 lines) ---")
                print("\n".join(log_path.read_text(encoding="utf-8").splitlines()[-30:]))
            details = {"run_id": args.run_id, "profile_id": status.get("profile_id")}
        elif args.cmd == "budget":
            rows = _rows(var / "budget.sqlite", "SELECT * FROM runs ORDER BY created_at")
            _print(rows)
            details = {"rows": len(rows)}
        elif args.cmd == "reviews":
            db = var / "uat" / "reviews.sqlite"
            where, params = ("WHERE user_id=?", (profiles.PREFIX + args.profile,))
            if not args.profile:
                where, params = "", ()
            rows = []
            for table in ("decisions", "report_decisions", "notes"):
                for row in _rows(db, f"SELECT * FROM {table} {where} ORDER BY id", params):
                    rows.append({"table": table, **row})
            _print(rows)
            details = {"rows": len(rows), "profile_id": args.profile}
        elif args.cmd == "verify-audit":
            results = verify_all(var)
            _print(results)
            broken = [r for r in results if not r["ok"]]
            if broken:
                print(f"FIRST INCONSISTENCY: {broken[0]['file']}: {broken[0]['first_problem']}")
                code = 1
            else:
                print("All audit chains verified.")
            details = {"files": len(results), "broken": len(broken)}
        elif args.cmd == "reset-pin":
            pin = store.reset_pin(args.profile_id, args.actor)
            print(f"Temporary PIN for {args.profile_id}: {pin}")
            print("Give it to the profile owner privately; it is not stored or logged anywhere.")
            details = {"profile_id": args.profile_id}
        elif args.cmd == "deactivate":
            store.deactivate(args.profile_id, args.actor)
            print("Deactivated.")
            details = {"profile_id": args.profile_id}
        elif args.cmd == "reactivate":
            store.reactivate(args.profile_id, args.actor)
            print("Reactivated; failed PIN attempts cleared.")
            details = {"profile_id": args.profile_id}
    except (profiles.ProfileError, live_runner.LiveError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        log.append(event, actor=args.actor, details={**details, "outcome": "error"})
        return 2
    log.append(
        event, actor=args.actor, details={**details, "outcome": "ok" if not code else "fail"}
    )
    return code


if __name__ == "__main__":
    sys.exit(main())
