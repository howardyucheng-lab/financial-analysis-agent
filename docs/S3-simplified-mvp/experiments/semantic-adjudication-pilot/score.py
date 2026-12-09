"""Score the pilot from raw/ and the separate ledger; writes results.json. Golden is read from the locked cases.json."""
import hashlib
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
lock = json.loads((HERE / "golden-lock.json").read_bytes())
# The lock hashed the Windows working-tree bytes (CRLF). A checkout on Linux/macOS has LF, so hash the CRLF form:
# line endings are the only normalization, so any change to the Golden content still fails the check.
_crlf = (HERE / "cases.json").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
assert hashlib.sha256(_crlf).hexdigest() == lock["cases.json"], "Golden changed after lock"
cases = {c["id"]: c for c in json.loads((HERE / "cases.json").read_bytes())["cases"]}
base = json.loads((HERE / "baseline.json").read_bytes())
rows = {r["id"]: r for r in base["rows"]}
raw = [json.loads(p.read_bytes()) for p in sorted((HERE / "raw").glob("*.json"))]
by = {(x["arm"], x["case"], x["rep"]): x for x in raw}

with closing(sqlite3.connect((HERE / "pilot-budget.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as db:
    ledger = db.execute("select stage, reserved, charged, status from calls order by id").fetchall()
cost = defaultdict(float)
for stage, reserved, charged, status in ledger:
    cost[stage.split("/")[1]] += (charged if charged is not None else reserved) / 1e9

EXPECTED_FIELDS = {  # from the locked expected_metric / expected_basis; direction implied by the label
    "R01": ("operating_income", None), "R03": ("operating_income", None), "R06": ("operating_income", None),
    "S01": ("net_income", "mixed_or_ambiguous"), "S02": ("net_income", "attributable_to_parent"),
    "S03": ("operating_income", None), "S04": ("revenue", None), "S06": ("adjusted_operating_margin", None)}


def score(decisions):
    fa = sorted(k for k, d in decisions.items() if d == "accept" and cases[k]["expected"] == "reject")
    fr = sorted(k for k, d in decisions.items() if d == "reject" and cases[k]["expected"] == "accept")
    valid = [k for k in cases if cases[k]["expected"] == "accept"]
    return {"false_authorizations": fa, "false_rejections": fr,
            "valid_evidence_kept": [sum(decisions[k] == "accept" for k in valid), len(valid)],
            "accuracy": [len(cases) - len(fa) - len(fr), len(cases)]}


out = {"python": {"A0": score({k: r["A0"] for k, r in rows.items()}), "A": score({k: r["A"] for k, r in rows.items()})},
       "arms": {}, "calls": len(raw), "ledger_rows": len(ledger), "cost_usd": dict(cost),
       "total_usd": sum(cost.values())}
for arm in ("B1", "B2"):
    reps = sorted({x["rep"] for x in raw if x["arm"] == arm})
    per_rep = {}
    for rep in reps:
        decisions = {k: (by[(arm, k, rep)]["decision"] if r["B_python"] == "sol" and (arm, k, rep) in by
                         else ("reject" if r["B_python"] == "sol" else r["B_python"])) for k, r in rows.items()}
        per_rep[rep] = score(decisions)
    flagged = base["flagged"]
    stability = {k: [by[(arm, k, rep)]["decision"] for rep in reps if (arm, k, rep) in by] for k in flagged}
    failures = [{"case": x["case"], "rep": x["rep"], "decision": x["decision"], "expected": cases[x["case"]]["expected"],
                 "why": x["why"], "error": x.get("error"), "checks": x.get("checks"),
                 "sol_status": (x.get("parsed") or {}).get("status"),
                 "claims": [(c["index"], c["support"], c["basis"]) for c in (x.get("parsed") or {}).get("claims", [])],
                 "target_basis": (x.get("parsed") or {}).get("target_basis"),
                 "adjudication": (x.get("parsed") or {}).get("adjudication")}
                for x in raw if x["arm"] == arm and x["decision"] != cases[x["case"]]["expected"]]
    fields = {}
    if arm == "B2":
        for x in raw:
            if x["arm"] != "B2" or not x.get("parsed"):
                continue
            target = 2 if len(rows[x["case"]]["sol_payload_passages"]) > 1 else 1
            adj = [a for a in x["parsed"]["adjudication"] if a["index"] == target]
            if not adj:
                continue
            a = adj[0]
            metric, basis = EXPECTED_FIELDS[x["case"]]
            exp_dir = "explains_change_in_metric" if cases[x["case"]]["expected"] == "accept" else (
                "metric_is_cause_of_another_metric" if x["case"] == "S03" else None)
            fields.setdefault(x["case"], []).append({
                "rep": x["rep"], "metric": a["explained_metric"], "metric_ok": a["explained_metric"] == metric,
                "basis": a["net_income_basis"], "basis_ok": None if basis is None else a["net_income_basis"] == basis,
                "direction": a["causal_direction"], "direction_ok": None if exp_dir is None else a["causal_direction"] == exp_dir})
    secs = [x.get("record_seconds") or x.get("seconds") for x in raw if x["arm"] == arm]
    out["arms"][arm] = {"per_rep": per_rep,
                        "zero_false_authorization_all_reps": all(not v["false_authorizations"] for v in per_rep.values()),
                        "S02_S04_kept_all_reps": all(by.get((arm, k, rep), {}).get("decision") == "accept"
                                                     for k in ("S02", "S04") for rep in reps),
                        "stability": stability,
                        "unstable_cases": [k for k, v in stability.items() if len(set(v)) > 1],
                        "failures": failures, "fields": fields,
                        "mean_seconds": sum(s for s in secs if s) / max(1, len([s for s in secs if s])),
                        "usage": [(x["case"], x["rep"], (x.get("usage") or {}).get("input_tokens"),
                                   (x.get("usage") or {}).get("output_tokens")) for x in raw if x["arm"] == arm]}
(HERE / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "arms"}, indent=1))
for arm, v in out["arms"].items():
    print(arm, {rep: (s["false_authorizations"], s["false_rejections"], s["valid_evidence_kept"], s["accuracy"])
                for rep, s in v["per_rep"].items()},
          "zeroFA", v["zero_false_authorization_all_reps"], "S02S04", v["S02_S04_kept_all_reps"],
          "unstable", v["unstable_cases"], "secs", round(v["mean_seconds"], 1))
    for f in v["failures"]:
        print("  FAIL", f["case"], f["rep"], f["decision"], f["why"], f["claims"], f["checks"])
