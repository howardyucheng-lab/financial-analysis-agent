"""AI-assisted scoring of the BC-61 runtime 1c7a5f6b (bc61-final-e2e) under METHODOLOGY v1.1. Offline.

Writes bc61-scores.json once (never overwrites). Earlier score files are inputs only and stay unchanged.
Roles: MDLZ/UNP/ORCL development; SHW re-run of a held-out company (official held-out result stays bb9bd377);
VZ regression case (decision D-b: correct refusal, not counted in coverage).
"""
import json
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
RUN, FOLDER = "1c7a5f6b", "bc61-final-e2e"
FP = "1c7a5f6be6079e48338696a3a4f75e8f9cdd97b005e5b63ea43c85f06b58db92"
F = "Fully"
P0349_NOTE = ("p0349 follows p0347 'Operating income decreased ... due to the following:' and explains operating income, not revenue. "
              "It entered the revenue question through BC-58 context expansion; Mini (Sol not routed) labeled it net_sales partial and "
              "Python authorized it via the 'Consolidated Results of Operations' heading. Every sentence is in the source, but "
              "'more than offset by increased input costs' and the cost atoms do not explain the revenue change.")

# (company, question, claim_no): atoms, faithful, note, scope_aligned (required financial measure and basis)
ATOMS = {
    ("MDLZ", "Q_REV_001", 1): (["Revenue increased FY2025 vs FY2024", "Driver: higher net pricing", "Driver: Evirth acquisition",
                                "Driver: favorable currency", "Offset: unfavorable volume/mix", "Offset: lapping distributor agreement"],
                               True, "Same content as bb9bd377 claim 1 (p0338).", True),
    ("MDLZ", "Q_REV_001", 2): (["FY2025 higher net pricing", "Pricing more than offset by increased input costs",
                                "Pricing more than offset by unfavorable volume/mix", "Pricing included 2024 carryover actions",
                                "Pricing included 2025 input-cost-driven actions", "Input costs driven by higher raw material costs",
                                "Lower manufacturing costs (productivity) partially offset input costs"],
                               True, P0349_NOTE + " 'driven mainly by' adds 'mainly' to 'driven by'; minor.", False),
    ("MDLZ", "Q_OPM_001", 1): (["FY2024 operating margin 17.4%", "FY2025 operating margin 9.2%", "Driver: mark-to-market derivatives",
                                "Driver: lower Adjusted OI margin", "Driver: acquisition-related items", "Driver: ERP implementation costs",
                                "Offset: lower restructuring charges", "Offset: lower impairment charges"], True, "Same as bb9bd377.", True),
    ("MDLZ", "Q_OPI_001", 1): (["FY2024 operating income $6.345B", "FY2025 operating income $3.548B", "Decline $2.797B (calculation)"],
                               True, "New numeric claim citing R1 facts f-97 and f-96.", True),
    ("MDLZ", "Q_OPI_001", 2): (["Currency items increased operating income by $94M", "Cause: favorable currency translation",
                                "Cause: extreme pricing in Argentina"], True, "Same as bb9bd377; the main drivers are still missing.", True),
    ("UNP", "Q_OCF_001", 1): (["FY2024 OCF $9.346B", "FY2025 OCF $9.290B", "OCF decreased"], True, "New numeric claim citing R1 row r015.", True),
    ("UNP", "Q_OCF_001", 2): (["OCF decreased FY2025 vs FY2024", "Cause: timing of tax payments", "Cause: purchased tax credits"],
                              True, "Same as bb9bd377; p0212 offset still missing (not proposed by Sol this run).", True),
}
DEV = {
    "MDLZ/Q_REV_001": ("△", "Claim 1 (p0338) covers all drivers and offsets, but claim 2 presents an operating-income explanation (p0349) "
                            "in the revenue answer. Proposed △ pending decision E1; bb9bd377 was ✓."),
    "MDLZ/Q_OPM_001": ("✓", "Same as bb9bd377."),
    "MDLZ/Q_OPI_001": ("△", "Numeric change plus p0351 currency offset only; p0349/p0350 main drivers not authorized."),
    "MDLZ/Q_NET_001": ("N/A", "Abstained; no evidence reached authorization."),
    "MDLZ/Q_NPM_001": ("N/A", "Abstained."),
    "UNP/Q_OCF_001": ("△", "Numeric change plus p0265; p0212 offset missing."),
    "UNP/Q_OCF_003": ("✓", "Reconciliation identical to bb9bd377: 10 rows, residual 0."),
    "UNP/Q_NET_001": ("N/A", "Abstained."),
}
SHW = {
    "SHW/Q_REV_001": ("✗", "Not selected (BC-59); unchanged from bb9bd377."),
    "SHW/Q_AR_001": ("✗", "Not selected (BC-59); unchanged from bb9bd377."),
}
VZ_REGRESSION = {
    "VZ/Q_NET_001": ("correct_refusal", "p0263 rejected as accounting_basis_mismatch; no answer. Decision D-b: correct refusal, "
                                        "not counted in coverage. Frozen Golden labels p0263 Partial; the project developer's ruling "
                                        "(not a valid partial answer) is applied. Golden unchanged."),
    "VZ/Q_REV_001": ("✗", "Missed authorization unchanged (BC-60, not fixed this round)."),
}
METRICS6 = ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities")


def record(ticker, qid):
    return json.loads((EX / FOLDER / f"live-{ticker}" / f"{qid}.json").read_bytes())


def claims():
    out = []
    for (t, q, n), (atoms, faithful, note, aligned) in ATOMS.items():
        r = record(t, q)
        c = r["claims"][n - 1]
        ev = {e["id"]: e for e in r["evidence"]}
        cands = {x["id"] for x in r["candidates"]}
        anchored_rows = {x["evidence_id"] for x in r.get("structured_rows") or []
                         if any("#" in (v.get("citation") or "") for v in (x.get("values") or {}).values())}
        cites = []
        for e in c["evidence_ids"]:
            valid = e in ev and (("#" in (ev[e].get("source_url") or "")) or e in cands or e in anchored_rows)
            cites.append({"evidence_id": e, "valid": valid, "entails_sentence": True, "entails_required_basis": aligned})
        out.append({"company": t, "question": q, "claim_no": n, "text": c["claim"], "citations": cites,
                    "atoms": [{"text": a, "label": F, "note": ""} for a in atoms],
                    "citation_complete": all(x["valid"] for x in cites), "faithful": faithful, "note": note,
                    "accounting_basis_aligned": aligned,
                    "accounting_basis": None if aligned else {"required": "explanation of the consolidated revenue change",
                                                              "source": "explanation of the operating income change (p0349)"}})
    for path in (EX / FOLDER).glob("live-*/Q_*.json"):
        t, q = path.parent.name[5:], path.stem
        for n in range(1, len(json.loads(path.read_bytes()).get("claims") or []) + 1):
            assert (t, q, n) in ATOMS, (t, q, n)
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
    t = {k: sum(v[0] == k for v in q.values()) for k in ("✓", "△", "✗", "N/A")}
    n = len(q) - t["N/A"]
    return {"complete": f"{t['✓']}/{n}", "partial": f"{t['△']}/{n}", "covered": f"{t['✓'] + t['△']}/{n}",
            "failed": f"{t['✗']}/{n}", "n_a": t["N/A"]}


def facts():
    dev = json.loads((EX / "three-company-golden-preflight/golden-provisional.json").read_bytes())["cases"]
    held = json.loads((EX / "held-out-shw-vz/golden-provisional.json").read_bytes())["cases"]
    out = {}
    for t, case in [*dev.items(), *held.items()]:
        sel = {(f["name"], f["period_end"]): f for f in json.loads((EX / FOLDER / f"live-{t}/screening.json").read_bytes())["selected_facts"]}
        rows = []
        for g in case["facts"]:
            if g.get("metric") not in METRICS6 or "usd" not in g:
                continue
            s = sel.get((g["metric"], g["end"]))
            rows.append("unavailable" if s is None else "match" if Decimal(str(s["value"])) == Decimal(g["usd"]) else "mismatch")
        out[t] = {k: rows.count(k) for k in ("match", "mismatch", "unavailable")} | {"golden": len(rows)}
    return out


def main():
    cl = claims()
    fv = facts()
    match = sum(v["match"] for v in fv.values()); mism = sum(v["mismatch"] for v in fv.values()); gold = sum(v["golden"] for v in fv.values())
    result = {
        "status": "AI-assisted (Claude); pending project developer approval", "runtime": RUN, "runtime_tree_sha256": FP,
        "output": f"experiments/{FOLDER}", "methodology": "METHODOLOGY.zh-TW.md v1.1",
        "claims": cl, "metrics": metrics(cl),
        "questions": {"development": {k: {"result": v[0], "note": v[1]} for k, v in DEV.items()},
                      "held_out_rerun_shw": {k: {"result": v[0], "note": v[1]} for k, v in SHW.items()},
                      "regression_vz": {k: {"result": v[0], "note": v[1]} for k, v in VZ_REGRESSION.items()}},
        "coverage": {"development": coverage(DEV), "held_out_official": "0/4 (bb9bd377, unchanged)"},
        "false_authorizations": {"development": 0, "regression_vz": 0,
                                 "flagged_for_decision": {"MDLZ/Q_REV_001 p0349": "Operating-income explanation authorized for the revenue "
                                                          "question. Not counted under the current definition (not Golden Reject, not local "
                                                          "scope, not accounting basis); decision E1."}},
        "missed_authorizations": {"development": 0, "regression_vz": 1},
        "numeric_benchmark": {"accuracy_of_available_values": f"{match}/{match + mism}", "availability_of_golden_values": f"{match + mism}/{gold}",
                              "unavailable_values": f"{sum(v['unavailable'] for v in fv.values())}/{gold}", "wrong_values": mism, "by_company": fv},
        "unchanged_vs_bb9bd377": "Original statement rows and signal judgements identical for all five companies; UNP reconciliation identical.",
    }
    with (HERE / "bc61-scores.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(result["metrics"]); print(result["coverage"]); print(result["numeric_benchmark"]["accuracy_of_available_values"],
                                                              result["numeric_benchmark"]["availability_of_golden_values"])


if __name__ == "__main__":
    main()
