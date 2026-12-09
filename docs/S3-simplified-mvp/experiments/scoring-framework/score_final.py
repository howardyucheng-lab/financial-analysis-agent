"""AI-assisted scoring of the final runtime bb9bd377 under METHODOLOGY.zh-TW.md, plus three-version comparison.

Offline; reads saved outputs only. Writes final-scores.json once (never overwrites).
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
sys.path.insert(0, str(HERE))
import rescore_baselines as base  # noqa: E402

RUN = "bb9bd377"
base.RUNS[RUN] = "final-e2e"
F = base.F
base.ATOMS.update({
    (RUN, "MDLZ", "Q_OPM_001", 1): ([("FY2024 operating margin 17.4%", F, ""), ("FY2025 operating margin 9.2%", F, ""),
                                     ("Driver: mark-to-market derivatives", F, ""), ("Driver: lower Adjusted OI margin", F, ""),
                                     ("Driver: acquisition-related items", F, ""), ("Driver: ERP implementation costs", F, ""),
                                     ("Offset: lower restructuring charges", F, ""), ("Offset: lower impairment charges", F, "")], True, ""),
    (RUN, "MDLZ", "Q_REV_001", 1): ([("Driver: higher net pricing", F, ""), ("Driver: Evirth acquisition", F, ""),
                                     ("Driver: favorable currency", F, ""), ("Offset: unfavorable volume/mix", F, ""),
                                     ("Offset: lapping distributor agreement", F, "")], True, ""),
    (RUN, "MDLZ", "Q_OPI_001", 1): ([("Currency items increased operating income by $94M", F, ""),
                                     ("Cause: favorable currency translation", F, ""), ("Cause: extreme pricing in Argentina", F, "")], True,
                                    "Faithful, but it is an offset to a $2,797M decline; the main drivers (p0349, p0350) are missing. Gap marked partial."),
    (RUN, "UNP", "Q_OCF_001", 1): ([("OCF decreased FY2025 vs FY2024", F, ""), ("Cause: timing of tax payments", F, ""),
                                    ("Cause: purchased tax credits", F, "")], True, "p0212 offset still missing (Known Limitation)."),
    (RUN, "VZ", "Q_NET_001", 1): ([("Consolidated net income change attributed to revenue factors", F, ""),
                                   ("Consolidated net income change attributed to operating-expense factors", F, "")], True,
                                  "The claim itself names consolidated net income, as the source does. The answer shows attributable-to-Verizon "
                                  "values without noting that Consolidated Net Income includes noncontrolling interests (P4a). Golden: Partial; system authorized as direct."),
})

DEV = {
    "MDLZ/Q_REV_001": ("✓", "p0338 five drivers and offsets; unchanged from ac22c780."),
    "MDLZ/Q_OPM_001": ("✓", "p0352 drivers and offsets complete."),
    "MDLZ/Q_OPI_001": ("△", "Only p0351 (+$94M currency) authorized; Sol rejected p0349 because it names no financial measure."),
    "MDLZ/Q_NET_001": ("N/A", "Abstained after receiving expanded passages; no cross-metric transfer."),
    "MDLZ/Q_NPM_001": ("N/A", "Abstained after receiving expanded passages; no cross-metric transfer."),
    "UNP/Q_OCF_001": ("△", "Same as ac22c780; p0212 offset rejected."),
    "UNP/Q_OCF_003": ("✓", "10 reconciliation rows, 7,138M to 9,290M, signs and anchors match the statement; residual 0."),
    "UNP/Q_NET_001": ("N/A", "No direct attribution; abstained."),
}
HELD = {
    "SHW/Q_REV_001": ("✗", "Not selected: income statement not located, revenue and net income unavailable (U1)."),
    "SHW/Q_AR_001": ("✗", "Not selected for the same reason (U1). Golden expected abstention, so this is a selection miss, not a wrong answer."),
    "VZ/Q_REV_001": ("✗", "Missed authorization: Golden Direct p0224 rank 15, Mini direct, Python unconfirmed_financial_scope."),
    "VZ/Q_NET_001": ("△", "p0263 cited (Golden Partial); attributable vs consolidated-with-NCI scope not stated (P4a)."),
}
METRICS6 = ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities")


def facts_check():
    dev = json.loads((EX / "three-company-golden-preflight/golden-provisional.json").read_bytes())["cases"]
    held = json.loads((EX / "held-out-shw-vz/golden-provisional.json").read_bytes())["cases"]
    out = {}
    for ticker, case in [*dev.items(), *held.items()]:
        system = {(f["name"], f["period_end"]): f for f in
                  json.loads((EX / f"final-e2e/live-{ticker}/screening.json").read_bytes())["selected_facts"]}
        rows = []
        for g in case["facts"]:
            if g.get("metric") not in METRICS6 or "usd" not in g:
                continue
            s = system.get((g["metric"], g["end"]))
            status = "unavailable" if s is None else "match" if Decimal(str(s["value"])) == Decimal(g["usd"]) else "mismatch"
            rows.append({"metric": g["metric"], "end": g["end"], "golden": g["usd"], "system": None if s is None else str(s["value"]),
                         "status": status, "anchored": bool(s and "#" in s["source_url"])})
        out[ticker] = {"rows": rows, "match": sum(r["status"] == "match" for r in rows),
                       "mismatch": sum(r["status"] == "mismatch" for r in rows),
                       "unavailable": sum(r["status"] == "unavailable" for r in rows), "golden": len(rows)}
    return out


def main():
    scored = base.score_run(RUN)
    facts = facts_check()
    tally = lambda q: {k: sum(v[0] == k for v in q.values()) for k in ("✓", "△", "✗", "N/A")}  # noqa: E731
    dev_t, held_t = tally(DEV), tally(HELD)
    prev = json.loads((HERE / "baseline-rescore.json").read_bytes())["runs"]
    result = {
        "methodology": "METHODOLOGY.zh-TW.md", "runtime_tree_sha256": "bb9bd377b6bc84b09aea63fd577341f23f29ae49578e8c2ff08c7faca17fef0f",
        "output": "experiments/final-e2e", "status": "AI-assisted (Claude); pending project developer approval",
        **scored,
        "questions": {"development": {k: {"result": v[0], "note": v[1]} for k, v in DEV.items()},
                      "held_out": {k: {"result": v[0], "note": v[1]} for k, v in HELD.items()}},
        "coverage": {"development": f"{dev_t['✓'] + dev_t['△']}/{len(DEV) - dev_t['N/A']}",
                     "held_out": f"{held_t['✓'] + held_t['△']}/{len(HELD) - held_t['N/A']}",
                     "development_tally": dev_t, "held_out_tally": held_t},
        "objective": {"development": "6/6 (rows identical to ac22c780)", "held_out": "4/4 (components sum to totals)"},
        "wrong_authorizations": 0, "missed_authorizations": {"development": 0, "held_out": 1},
        "financial_values": facts,
        "comparison": {run: {"metrics": prev[run]["metrics"], "narrative_coverage": prev[run]["narrative_coverage"],
                             "missed_authorizations": prev[run]["missed_authorizations"]} for run in prev},
        "limitations": ["Single run per company.", "One rater; AI-assisted until approved.",
                        "SHW segment-scope test not exercised (Q_REV_001 not selected).",
                        "Held-out sample: 2 companies, 4 expected narrative questions."],
    }
    with (HERE / "final-scores.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(scored["metrics"]); print(result["coverage"])
    for t, v in facts.items():
        print(t, {k: v[k] for k in ("match", "mismatch", "unavailable", "golden")}, [(r["metric"], r["end"]) for r in v["rows"] if r["status"] != "match"])


if __name__ == "__main__":
    main()
