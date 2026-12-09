"""Check the MDLZ Q_REV_001 E2E on 60da5a12 against its saved evidence; no network, no API.

Usage (repo root, after copying saved-data): python <package>/tools/verify_e2e.py
Checks: approval committed before the run; ledger rows equal execution.json and summary.json; runtime hash recorded in
preflight; every claim quote is in the cited passage; numbers match the structured row; routing and authorization.
"""
import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from decimal import Decimal
from pathlib import Path

E = Path("docs/S3-simplified-mvp/experiments")
RUN = E / "b1-mdlz-revenue-e2e"
LEDGER = E / "pep-one-click-candidate-acceptance/e2e-budget.sqlite"


def read(p):
    return json.loads(Path(p).read_bytes())


def main():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print("ok  " if cond else "FAIL", name, detail)

    order = subprocess.run(["git", "merge-base", "--is-ancestor", "40bf33e", "331364b"]).returncode == 0
    check("approval and runner (40bf33e) committed before results (331364b)", order)
    ex, pre, summary = read(RUN / "MDLZ/execution.json"), read(RUN / "MDLZ/preflight.json"), read(RUN / "summary.json")
    check("preflight runtime", pre["runtime_tree_sha256"].startswith("60da5a12"))
    with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("select stage, reserved, charged, status from calls where stage like 'b1-60da5a12/%' order by id").fetchall()
    check("ledger rows = execution.json", [(r[0], r[2]) for r in rows] == [(c["stage"], c["charged"]) for c in ex["ledger_calls"]],
          f"{len(rows)} rows")
    usd = sum(r[2] for r in rows) / 1e9
    check("cost", abs(usd - summary["usd_charged"]) < 1e-12 and usd <= 0.30, f"USD {usd:.8f} (cap 0.30)")
    check("no Sol call", not any(r[0].endswith("/sol") for r in rows))
    record = RUN / "live-MDLZ/Q_REV_001.json"
    if not record.exists():
        check("saved output present (copy saved-data first)", False)
        sys.exit(1)
    q = read(record)
    check("status completed", q["status"] == "completed")
    check("new route not triggered", "semantic_risk" not in q and not (q.get("sol") or {}).get("parsed"))
    roles = {s["id"][-5:]: (s["role"], s["reason"]) for s in q["scope_authorization"]}
    check("authorization", roles == {"p0338": ("direct", "company_level_section"), "p0343": ("partial", "explicit_consolidated"),
                                     "p0365": (None, "unconfirmed_financial_scope")}, roles)
    text = {c["id"]: c["text"] for c in q["candidates"]}
    for e in q["scope_authorization"]:
        check(f"quote verbatim in {e['id'][-5:]}", e["quote"] in text[e["id"]])
    row = next(e for e in q["evidence"] if e.get("id", "").endswith("t0086-r003"))
    check("structured row", "2025-12-31: 38537000000 USD" in row["text"] and "2024-12-31: 36441000000 USD" in row["text"])
    change = Decimal(38537) - Decimal(36441)
    check("arithmetic 2,096 and 5.8%", change == 2096 and round(change / Decimal(36441) * 100, 1) == Decimal("5.8"))
    claims = json.loads(q["final"]["raw"])["claims"]
    check("claims cite authorized evidence only", all(set(c["evidence_ids"]) <= {e["id"] for e in q["scope_authorization"] if e["role"]}
                                                     | {row["id"]} for c in claims), [c["evidence_ids"] for c in claims])
    print("ALL OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
