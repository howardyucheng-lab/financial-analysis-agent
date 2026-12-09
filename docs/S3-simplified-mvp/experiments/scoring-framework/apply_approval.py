"""Apply the project developer's 2026-12-09 approval decisions; write approved-scores.json once.

Inputs (unchanged): baseline-rescore.json, final-scores.json. Every change is listed in
"changes" and in SCORING-CHANGELOG.zh-TW.md.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPROVAL_TEXT = ("A、B 原則同意，VZ 依要求調整；C 同意；D1 選甲；MDLZ Q_OPI_001 維持 △；VZ Q_NET_001 改為 ✗；"
                 "數值 Benchmark 分列；Development 區分完整 3/5 與部分 2/5；Held-out 有效覆蓋 0/4。")

# Required accounting basis of each answered claim versus the basis of the cited source.
# Only VZ Q_NET_001 differs: R1 is net income attributable to Verizon; p0263 speaks of
# Consolidated Net Income, which includes noncontrolling interests.
BASIS_MISMATCH = {("bb9bd377", "VZ", "Q_NET_001", 1): {
    "required_basis": "net income attributable to parent (R1, us-gaap:NetIncomeLoss)",
    "source_basis": "Consolidated Net Income including noncontrolling interests (p0263)",
    "authorization": "Python role=direct, reason=explicit_consolidated; Sol target_basis=consolidated_net_income",
}}


def per_claim(run, claims):
    out = []
    for c in claims:
        key = (run, c["company"], c["question"], c["claim_no"])
        mismatch = BASIS_MISMATCH.get(key)
        cites = [{**x, "valid": x["valid"], "entails_sentence": x["entails"],
                  "entails_required_basis": x["entails"] and not mismatch} for x in c["citations"]]
        for x in cites:
            x.pop("entails", None)
        out.append({**c, "citations": cites, "accounting_basis_aligned": not mismatch,
                    "accounting_basis": mismatch, "text_support_atoms": c["atoms"],
                    "answers_question_on_required_basis": not mismatch})
    return out


def metrics(claims):
    cites = [x for c in claims for x in c["citations"]]
    atoms = [a for c in claims for a in c["atoms"]]
    atoms_req = [a for c in claims for a in c["atoms"] if c["accounting_basis_aligned"]]
    f = lambda a, b: f"{a}/{b}"  # noqa: E731
    return {
        "atomic_text_support_fully": f(sum(a["label"] == "Fully" for a in atoms), len(atoms)),
        "atomic_support_on_required_basis": f(sum(a["label"] == "Fully" for a in atoms_req), len(atoms)),
        "citation_validity": f(sum(x["valid"] for x in cites), len(cites)),
        "citation_entailment_sentence": f(sum(x["entails_sentence"] for x in cites), len(cites)),
        "citation_entailment_required_basis": f(sum(x["entails_required_basis"] for x in cites), len(cites)),
        "citation_completeness": f(sum(c["citation_complete"] for c in claims), len(claims)),
        "claim_faithfulness_to_source": f(sum(c["faithful"] for c in claims), len(claims)),
        "accounting_basis_alignment": f(sum(c["accounting_basis_aligned"] for c in claims), len(claims)),
    }


def coverage(q):
    t = {k: sum(v["result"] == k for v in q.values()) for k in ("✓", "△", "✗", "N/A")}
    n = len(q) - t["N/A"]
    return {"complete": f"{t['✓']}/{n}", "partial": f"{t['△']}/{n}", "covered": f"{t['✓'] + t['△']}/{n}",
            "failed": f"{t['✗']}/{n}", "n_a": t["N/A"], "tally": t}


def main():
    base = json.loads((HERE / "baseline-rescore.json").read_bytes())
    final = json.loads((HERE / "final-scores.json").read_bytes())
    changes = []
    runs = {}
    for run, r in base["runs"].items():
        claims = per_claim(run, r["claims"])
        q = r["questions_narrative"]
        runs[run] = {"runtime_fingerprint": r["runtime_fingerprint"], "output": r["output"], "claims": claims,
                     "metrics": metrics(claims), "questions": {"development": q},
                     "coverage": {"development": coverage(q)},
                     "false_authorizations": {"development": 0}, "missed_authorizations": {"development": r["missed_authorizations"]},
                     "question_status": "Human-approved (ac22c780 human scores; ddeed15d via approval package B)"}
    claims = per_claim("bb9bd377", final["claims"])
    dev = final["questions"]["development"]
    held = {k: dict(v) for k, v in final["questions"]["held_out"].items()}
    old = held["VZ/Q_NET_001"]["result"]
    held["VZ/Q_NET_001"] = {"result": "✗", "note": "Answer generated, but cites Consolidated Net Income (incl. NCI) for a question whose verified basis is "
                            "net income attributable to Verizon; not a valid partial answer (project developer decision).",
                            "generated_answer_with_basis_error": True}
    changes.append({"item": "VZ/Q_NET_001 question result", "from": old, "to": "✗", "by": "project developer"})
    changes.append({"item": "VZ/Q_NET_001 claim 1", "from": "entailment 1/1, basis not scored",
                    "to": "sentence entailment yes; required-basis entailment no; accounting basis misaligned", "by": "project developer request; Claude re-check"})
    changes.append({"item": "False authorizations (held-out)", "from": 0, "to": 1, "by": "Claude, per definition; see changelog",
                    "reason": "The authorization step accepted p0263 as direct support at basis consolidated_net_income for a question whose verified basis is "
                              "attributable net income. The definition counts authorizing evidence outside the question's required financial scope; "
                              "accounting basis is part of scope (Faithfulness: 期間、口徑、層級). Re-checking every earlier claim under the same reading finds no other case."})
    runs["bb9bd377"] = {"runtime_fingerprint": final["runtime_tree_sha256"], "output": final["output"], "claims": claims,
                        "metrics": metrics(claims), "questions": {"development": dev, "held_out": held},
                        "coverage": {"development": coverage(dev), "held_out": coverage(held)},
                        "held_out_generated_answers_with_basis_error": 1,
                        "false_authorizations": {"development": 0, "held_out": 1},
                        "missed_authorizations": {"development": 0, "held_out": 1},
                        "objective": final["objective"], "question_status": "Human-approved 2026-12-09"}
    vals = final["financial_values"]
    golden = sum(v["golden"] for v in vals.values())
    match = sum(v["match"] for v in vals.values())
    numeric = {"accuracy_of_available_values": f"{match}/{match + sum(v['mismatch'] for v in vals.values())}",
               "availability_of_golden_values": f"{match + sum(v['mismatch'] for v in vals.values())}/{golden}",
               "unavailable_values": f"{sum(v['unavailable'] for v in vals.values())}/{golden}",
               "wrong_values": sum(v["mismatch"] for v in vals.values()),
               "unavailable_detail": [f"{t} {r['metric']} {r['end']}" for t, v in vals.items() for r in v["rows"] if r["status"] == "unavailable"],
               "by_company": {t: {k: v[k] for k in ("match", "mismatch", "unavailable", "golden")} for t, v in vals.items()},
               "scope": "6 metrics x 2 periods per company against frozen Golden; SHW operating income not reported and excluded"}
    out = {"status": "Human-approved", "approved_on": "2026-12-09", "approval_text": APPROVAL_TEXT,
           "methodology": "METHODOLOGY.zh-TW.md (v1.1 clarification: accounting basis is part of financial scope)",
           "inputs_unchanged": ["baseline-rescore.json", "final-scores.json"], "changes": changes,
           "runs": runs, "numeric_benchmark": numeric,
           "decisions": {"D1": "甲：記錄 SHW 部門範圍測試未執行，不增加測試公司", "commercial_efficiency": "Not Evaluated"},
           "limitations": final["limitations"] + ["VZ Q_NET_001 accounting-basis error counted as one held-out false authorization."]}
    with (HERE / "approved-scores.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for run, r in runs.items():
        print(run, r["metrics"], {k: {x: y for x, y in v.items() if x != "tally"} for k, v in r["coverage"].items()},
              r["false_authorizations"])
    print(numeric)


if __name__ == "__main__":
    main()
