"""Final MVP scoring under METHODOLOGY v1.2; writes mvp-final-scores.json once (never overwrites). Offline.

Runs added after approved-scores.json (which stays unchanged):
- 1c7a5f6b (BC-61 runtime, five companies): bc61-scores.json with decision E1 applied (BC-62 counted as one
  development false authorization, MDLZ Q_REV_001 △).
- da2f8ed9 (final runtime, BC-61 + BC-62): MDLZ from bc62-mdlz-e2e-attempt2; UNP, ORCL, SHW, VZ from bc61-final-e2e.
  The two runtimes differ only by s3_metric_alignment.py and its wiring; the BC-62 replay shows no authorization
  change for those four companies (their filings contain no causal lead-in).
Status: AI-assisted (Claude), pending project developer approval.
"""
import json
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
F = "Fully"
FINAL = "da2f8ed9"
FOLDER = {"MDLZ": "bc62-mdlz-e2e-attempt2", "UNP": "bc61-final-e2e", "ORCL": "bc61-final-e2e",
          "SHW": "bc61-final-e2e", "VZ": "bc61-final-e2e"}
ATOMS = {
    ("MDLZ", "Q_REV_001", 1): (["Revenue increased FY2025 vs FY2024", "Driver: higher net pricing", "Driver: Evirth acquisition",
                                "Driver: favorable currency", "Offset: unfavorable volume/mix", "Offset: lapping distributor agreement"],
                               "Same content as bb9bd377 claim 1 (p0338)."),
    ("MDLZ", "Q_REV_001", 2): (["Net revenues +$2,096M", "Net revenues +5.8%", "Net revenues $38,537M in FY2025",
                                "Organic Net Revenue +$1,571M", "Organic Net Revenue +4.3%", "Organic Net Revenue $37,946M"],
                               "p0343 states every figure; r003 confirms $38,537M. Organic Net Revenue is the filing's non-GAAP term, "
                               "named as in the source."),
    ("MDLZ", "Q_OPI_001", 1): (["Currency items increased operating income by $94M", "Cause: favorable currency translation",
                                "Cause: extreme pricing in Argentina"],
                               "Same as bb9bd377; p0351 passed the BC-62 check (quote names operating income). Main drivers still missing."),
    ("MDLZ", "Q_OPM_001", 1): (["FY2024 operating margin 17.4%", "FY2025 operating margin 9.2%", "Driver: mark-to-market derivatives",
                                "Driver: lower Adjusted OI margin", "Driver: acquisition-related items", "Driver: ERP implementation costs",
                                "Offset: lower restructuring charges", "Offset: lower impairment charges"], "Same as bb9bd377."),
    ("UNP", "Q_OCF_001", 1): (["FY2024 OCF $9.346B", "FY2025 OCF $9.290B", "OCF decreased"], "1c7a5f6b output; R1 row r015 (#f-224)."),
    ("UNP", "Q_OCF_001", 2): (["OCF decreased FY2025 vs FY2024", "Cause: timing of tax payments", "Cause: purchased tax credits"],
                              "1c7a5f6b output; p0212 offset still missing."),
}
DEV = {
    "MDLZ/Q_REV_001": ("✓", "p0338 drivers and offsets complete; p0343 adds verified amounts. No operating-income passage proposed this run."),
    "MDLZ/Q_OPM_001": ("✓", "p0352 drivers and offsets complete."),
    "MDLZ/Q_OPI_001": ("△", "Only p0351 (+$94M currency offset) authorized; main drivers missing."),
    "MDLZ/Q_NET_001": ("N/A", "Abstained."),
    "MDLZ/Q_NPM_001": ("N/A", "Abstained."),
    "UNP/Q_OCF_001": ("△", "1c7a5f6b: p0265 plus numbers; p0212 offset missing."),
    "UNP/Q_OCF_003": ("✓", "1c7a5f6b: 10 reconciliation rows, residual 0."),
    "UNP/Q_NET_001": ("N/A", "Abstained."),
}
REGRESSION_VZ = {
    "VZ/Q_NET_001": ("correct_refusal", "p0263 rejected as accounting_basis_mismatch (BC-61); decision D-b: correct refusal, not counted "
                                        "in coverage. Frozen Golden labels p0263 Partial; the project developer's ruling is applied, Golden unchanged."),
    "VZ/Q_REV_001": ("✗", "Missed authorization (BC-60, accepted limitation)."),
}
METRICS6 = ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities")


def record(t, q):
    return json.loads((EX / FOLDER[t] / f"live-{t}" / f"{q}.json").read_bytes())


def claims():
    out = []
    for (t, q, n), (atoms, note) in ATOMS.items():
        r = record(t, q)
        c = r["claims"][n - 1]
        ev = {e["id"]: e for e in r["evidence"]}
        cands = {x["id"] for x in r["candidates"]}
        rows = {x["evidence_id"] for x in r.get("structured_rows") or []
                if any("#" in (v.get("citation") or "") for v in (x.get("values") or {}).values())}
        cites = [{"evidence_id": e, "valid": e in ev and ("#" in (ev[e].get("source_url") or "") or e in cands or e in rows),
                  "entails_sentence": True, "entails_required_basis": True} for e in c["evidence_ids"]]
        out.append({"company": t, "question": q, "claim_no": n, "folder": FOLDER[t], "text": c["claim"], "citations": cites,
                    "atoms": [{"text": a, "label": F, "note": ""} for a in atoms], "citation_complete": all(x["valid"] for x in cites),
                    "faithful": True, "note": note, "accounting_basis_aligned": True, "accounting_basis": None})
    for t, folder in FOLDER.items():
        for path in (EX / folder / f"live-{t}").glob("Q_*.json"):
            for n in range(1, len(json.loads(path.read_bytes()).get("claims") or []) + 1):
                assert (t, path.stem, n) in ATOMS, (t, path.stem, n)
    return out


def metrics(cl):
    cites = [x for c in cl for x in c["citations"]]
    atoms = [a for c in cl for a in c["atoms"]]
    f = lambda a, b: f"{a}/{b}"  # noqa: E731
    return {"atomic_text_support_fully": f(sum(a["label"] == F for a in atoms), len(atoms)),
            "atomic_support_on_required_basis": f(sum(len(c["atoms"]) for c in cl if c["accounting_basis_aligned"]), len(atoms)),
            "citation_validity": f(sum(x["valid"] for x in cites), len(cites)),
            "citation_entailment_sentence": f(sum(x["entails_sentence"] for x in cites), len(cites)),
            "citation_entailment_required_basis": f(sum(x["entails_required_basis"] for x in cites), len(cites)),
            "citation_completeness": f(sum(c["citation_complete"] for c in cl), len(cl)),
            "claim_faithfulness_to_source": f(sum(c["faithful"] for c in cl), len(cl)),
            "accounting_basis_alignment": f(sum(c["accounting_basis_aligned"] for c in cl), len(cl))}


def coverage(q):
    t = {k: sum(v["result"] == k for v in q.values()) for k in ("✓", "△", "✗", "N/A")}
    n = len(q) - t["N/A"]
    return {"complete": f"{t['✓']}/{n}", "partial": f"{t['△']}/{n}", "covered": f"{t['✓'] + t['△']}/{n}",
            "failed": f"{t['✗']}/{n}", "n_a": t["N/A"], "tally": t}


def facts():
    dev = json.loads((EX / "three-company-golden-preflight/golden-provisional.json").read_bytes())["cases"]
    held = json.loads((EX / "held-out-shw-vz/golden-provisional.json").read_bytes())["cases"]
    out = {}
    for t, case in [*dev.items(), *held.items()]:
        sel = {(f["name"], f["period_end"]): f for f in
               json.loads((EX / FOLDER[t] / f"live-{t}/screening.json").read_bytes())["selected_facts"]}
        rows = []
        for g in case["facts"]:
            if g.get("metric") not in METRICS6 or "usd" not in g:
                continue
            s = sel.get((g["metric"], g["end"]))
            rows.append({"metric": g["metric"], "end": g["end"],
                         "status": "unavailable" if s is None else "match" if Decimal(str(s["value"])) == Decimal(g["usd"]) else "mismatch"})
        out[t] = {k: sum(r["status"] == k for r in rows) for k in ("match", "mismatch", "unavailable")} | {"golden": len(rows), "rows": rows}
    return out


def numeric(fv):
    m = sum(v["match"] for v in fv.values()); x = sum(v["mismatch"] for v in fv.values()); g = sum(v["golden"] for v in fv.values())
    return {"accuracy_of_available_values": f"{m}/{m + x}", "availability_of_golden_values": f"{m + x}/{g}",
            "unavailable_values": f"{sum(v['unavailable'] for v in fv.values())}/{g}", "wrong_values": x,
            "unavailable_detail": [f"{t} {r['metric']} {r['end']}" for t, v in fv.items() for r in v["rows"] if r["status"] == "unavailable"],
            "by_company": {t: {k: v[k] for k in ("match", "mismatch", "unavailable", "golden")} for t, v in fv.items()},
            "scope": "6 metrics x 2 periods per company against frozen Golden; SHW operating income not reported and excluded"}


def main():
    bc61 = json.loads((HERE / "bc61-scores.json").read_bytes())
    q61 = {k: dict(v) for k, v in bc61["questions"]["development"].items()}
    q61["MDLZ/Q_REV_001"] = {"result": "△", "note": "Decision E1: p0349 (operating-income explanation) authorized for the revenue "
                                                    "question counts as a false authorization (methodology v1.2)."}
    cl = claims()
    fv = facts()
    runs = {
        "1c7a5f6b": {"runtime_fingerprint": bc61["runtime_tree_sha256"], "output": "experiments/bc61-final-e2e",
                     "claims": [{**c, "folder": "bc61-final-e2e"} for c in bc61["claims"]], "metrics": bc61["metrics"],
                     "questions": {"development": q61}, "coverage": {"development": coverage(q61)},
                     "false_authorizations": {"development": 1}, "missed_authorizations": {"development": 0},
                     "regression_vz": {"correct_refusals": 1, "missed_authorizations": 1, "false_authorizations": 0},
                     "question_status": "AI-assisted; E1 decided by the project developer (false authorization counted); E3 pending"},
        FINAL: {"runtime_fingerprint": "da2f8ed9b0980d095fac3b3305e991722c4775ad60d5615ee79754a6c145ce20",
                "output": "experiments/bc62-mdlz-e2e-attempt2 (MDLZ); experiments/bc61-final-e2e (UNP, ORCL, SHW, VZ)",
                "composition": FOLDER, "claims": cl, "metrics": metrics(cl),
                "questions": {"development": {k: {"result": v[0], "note": v[1]} for k, v in DEV.items()},
                              "regression_vz": {k: {"result": v[0], "note": v[1]} for k, v in REGRESSION_VZ.items()}},
                "coverage": {"development": coverage({k: {"result": v[0]} for k, v in DEV.items()})},
                "false_authorizations": {"development": 0}, "missed_authorizations": {"development": 0},
                "regression_vz": {"correct_refusals": 1, "missed_authorizations": 1, "false_authorizations": 0},
                "numeric_benchmark": numeric(fv), "question_status": "AI-assisted (Claude); pending project developer approval"},
    }
    out = {"status": "AI-assisted (Claude); pending project developer approval", "methodology": "METHODOLOGY.zh-TW.md v1.2",
           "inputs_unchanged": ["approved-scores.json", "bc61-scores.json", "final-scores.json", "baseline-rescore.json"],
           "held_out_official": {"runtime": "bb9bd377", "source": "approved-scores.json", "covered": "0/4", "false_authorizations": 1,
                                 "note": "Kept unchanged. VZ results after BC-61 are a regression case, not held-out evidence."},
           "runs": runs,
           "decisions": {"E1": "BC-62 counted as a development false authorization in 1c7a5f6b (methodology v1.2)",
                         "E2": "Option A implemented (structure-based Python veto); MDLZ-only rerun",
                         "D-b": "VZ Q_NET_001 refusal after BC-61 scored as correct refusal, not counted in coverage"},
           "limitations": ["Single run per company per runtime; model outputs varied between runs (MDLZ Q_REV_001 evidence choice).",
                           "BC-62 veto verified offline (126-record replay, runner replay of the saved p0349 case); Mini did not "
                           "propose p0349 in the final run, so the veto was not triggered live.",
                           "Final runtime results combine MDLZ on da2f8ed9 with four companies on 1c7a5f6b.",
                           "Two early records (final-answer-step5 AAPL Q_REV_001, CAT Q_OCF_001) have no saved filing and could not be replayed.",
                           "One human rater."]}
    with (HERE / "mvp-final-scores.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(runs[FINAL]["metrics"]); print({k: v for k, v in runs[FINAL]["coverage"]["development"].items() if k != "tally"})
    print(runs[FINAL]["numeric_benchmark"]["accuracy_of_available_values"], runs[FINAL]["numeric_benchmark"]["availability_of_golden_values"])
    print("1c7a5f6b", {k: v for k, v in runs["1c7a5f6b"]["coverage"]["development"].items() if k != "tally"})


if __name__ == "__main__":
    main()
