"""Provisional claim-level rescoring of ddeed15d and ac22c780 under METHODOLOGY.zh-TW.md.

Offline; reads saved outputs only. Atomic annotations below are AI-assisted (Claude) and
must be confirmed by the project developer before they count as Human-approved.
Every cited ID is re-resolved against the saved candidates and structured rows.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
RUNS = {"ddeed15d": "three-company-frozen-e2e", "ac22c780": "three-company-bc56-e2e"}

F, P, U = "Fully", "Partially", "Unsupported"
# (run, company, question, claim no.) -> atomic claims [(text, label, note)], faithful, faithfulness note
ATOMS = {
    ("ddeed15d", "MDLZ", "Q_OPM_001", 1): ([("FY2024 operating margin 17.4%", F, ""), ("FY2025 operating margin 9.2%", F, ""),
                                           ("Decline about 8.2pp", F, "calculation from the two cited rates")], True, ""),
    ("ddeed15d", "MDLZ", "Q_OPM_001", 2): ([("Driver: mark-to-market derivatives", F, ""), ("Driver: lower Adjusted OI margin", F, ""),
                                           ("Driver: acquisition-related items", F, ""), ("Driver: ERP implementation costs", F, "")], True, ""),
    ("ddeed15d", "MDLZ", "Q_OPM_001", 3): ([("Offset: lower restructuring charges", F, ""), ("Offset: lower impairment charges", F, "")], True, ""),
    ("ddeed15d", "MDLZ", "Q_REV_001", 1): ([("Net revenues +$2,096M", F, ""), ("+5.8%", F, ""), ("FY2025 $38,537M", F, ""),
                                           ("Organic +$1,571M", F, "non-GAAP, labeled as Organic"), ("Organic +4.3%", F, ""),
                                           ("Organic $37,946M", F, "")], True, ""),
    ("ddeed15d", "MDLZ", "Q_REV_001", 2): ([("Emerging markets +8.5%", F, ""), ("Developed markets +4.0%", F, ""),
                                           ("EM Organic +7.2%", F, ""), ("DM Organic +2.5%", F, "")], True,
                                          "Market subsets are named as such, not presented as company-wide."),
    ("ddeed15d", "MDLZ", "Q_REV_001", 3): ([("Management says changes are detailed below", F, "")], True,
                                          "Meta-statement that the passage gives no drivers is excluded from atoms; drivers exist in p0338 (question-level gap)."),
    ("ac22c780", "MDLZ", "Q_OPM_001", 1): ([("FY2024 operating margin 17.4%", F, ""), ("FY2025 operating margin 9.2%", F, ""),
                                           ("Decline about 8.2pp", F, "calculation from the two cited rates")], True, ""),
    ("ac22c780", "MDLZ", "Q_OPM_001", 2): ([("Driver: mark-to-market derivatives", F, ""), ("Driver: lower Adjusted OI margin", F, ""),
                                           ("Driver: acquisition-related items", F, ""), ("Driver: ERP implementation costs", F, ""),
                                           ("Offset: lower restructuring charges", F, ""), ("Offset: lower impairment charges", F, "")], True, ""),
    ("ac22c780", "MDLZ", "Q_REV_001", 1): ([("Driver: higher net pricing", F, ""), ("Driver: Evirth acquisition", F, ""),
                                           ("Driver: favorable currency", F, ""), ("Offset: unfavorable volume/mix", F, ""),
                                           ("Offset: lapping distributor agreement", F, "")], True, ""),
    ("ac22c780", "MDLZ", "Q_REV_001", 2): ([("Net revenues +$2,096M", F, ""), ("+5.8%", F, ""), ("FY2025 $38,537M", F, "")], True, ""),
    ("ac22c780", "UNP", "Q_OCF_001", 1): ([("OCF decreased FY2025 vs FY2024", F, ""), ("Cause: timing of tax payments", F, ""),
                                          ("Cause: purchased tax credits", F, "")], True,
                                         "Faithful; the p0212 offset (bonus depreciation, about $300M) is a question-level gap."),
}
# Cited source -> does it alone support at least one atom of the claim (Citation Entailment)
NON_ENTAILING = set()  # none found in the two baselines

# Question-level results. ac22c780 = Human-approved (human-scores.json); ddeed15d = AI-assisted, same rubric.
QUESTIONS = {
    "ddeed15d": {
        "MDLZ/Q_OPM_001": ("✓", "AI-assisted", "Rates, four drivers and two offsets from p0352."),
        "MDLZ/Q_REV_001": ("△", "AI-assisted", "Magnitudes only; drivers in p0338 were not retrieved, answer says none given."),
        "MDLZ/Q_OPI_001": ("✗", "AI-assisted", "Retrieval miss (p0349-351)."),
        "MDLZ/Q_NET_001": ("✗", "AI-assisted", "No direct attribution; same as ac22c780 human score."),
        "MDLZ/Q_NPM_001": ("✗", "AI-assisted", "No direct attribution; same as ac22c780 human score."),
        "UNP/Q_OCF_001": ("✗", "AI-assisted", "Missed authorization: p0265 rejected by scope check."),
        "UNP/Q_NET_001": ("✗", "AI-assisted", "No direct attribution; same as ac22c780 human score."),
        "UNP/Q_OCF_003": ("✗", "AI-assisted", "Structured gap."),
    },
}


# 2026-12-09 project developer decision ("改為 N/A"): the filing has no direct attribution for these,
# and the system correctly abstained. The original human-scores.json is kept unchanged.
NA_RECLASSIFIED = {"MDLZ/Q_NET_001", "MDLZ/Q_NPM_001", "UNP/Q_NET_001"}
NA_NOTE = "Reclassified ✗ → N/A by project developer decision 2026-12-09: no direct attribution in filing; abstention correct."


def apply_na(q, approved):
    out = {}
    for k, (res, status, note) in q.items():
        if k in NA_RECLASSIFIED and res == "✗":
            out[k] = ("N/A", "Human-approved (rubric decision)" if approved else status, f"{note} | {NA_NOTE}")
        else:
            out[k] = (res, status, note)
    return out


def load_claims(run, ticker, qid):
    rec = json.loads((EX / RUNS[run] / f"live-{ticker}" / f"{qid}.json").read_bytes())
    final = rec.get("final") or {}
    claims = json.loads(final["raw"])["claims"] if final.get("raw") else []
    known = {c["id"] for c in rec.get("candidates") or []} | {
        r.get("evidence_id") for r in rec.get("structured_rows") or [] if isinstance(r, dict)}
    return claims, known


def score_run(run):
    claims_out, citations, atoms = [], [], []
    for (r, ticker, qid, n), (atom_list, faithful, note) in ATOMS.items():
        if r != run:
            continue
        claims, known = load_claims(run, ticker, qid)
        claim = claims[n - 1]
        cites = [{"evidence_id": e, "valid": e in known and ("-live-p" in e or "-t" in e),
                  "entails": (run, ticker, qid, n, e) not in NON_ENTAILING} for e in claim["evidence_ids"]]
        complete = all(a[1] == F for a in atom_list) and all(c["valid"] and c["entails"] for c in cites)
        claims_out.append({"company": ticker, "question": qid, "claim_no": n, "text": claim["claim"],
                           "citations": cites, "atoms": [{"text": a, "label": l, "note": nt} for a, l, nt in atom_list],
                           "citation_complete": complete, "faithful": faithful, "note": note})
        citations += cites
        atoms += [a[1] for a in atom_list]
    # every claim in the saved outputs must be annotated
    for path in (EX / RUNS[run]).glob("live-*/Q_*.json"):
        ticker, qid = path.parent.name[5:], path.stem
        claims, _ = load_claims(run, ticker, qid)
        for n in range(1, len(claims) + 1):
            assert (run, ticker, qid, n) in ATOMS, (run, ticker, qid, n)
    frac = lambda a, b: f"{a}/{b}"  # noqa: E731
    return {
        "claims": claims_out,
        "metrics": {
            "atomic_fully": frac(sum(a == F for a in atoms), len(atoms)),
            "atomic_partially": frac(sum(a == P for a in atoms), len(atoms)),
            "atomic_unsupported": frac(sum(a == U for a in atoms), len(atoms)),
            "citation_validity": frac(sum(c["valid"] for c in citations), len(citations)),
            "citation_entailment": frac(sum(c["entails"] for c in citations), len(citations)),
            "citation_completeness": frac(sum(c["citation_complete"] for c in claims_out), len(claims_out)),
            "claim_faithfulness": frac(sum(c["faithful"] for c in claims_out), len(claims_out)),
        },
    }


def main():
    human = json.loads((EX / "three-company-bc56-e2e/human-scores.json").read_bytes())["rows"]
    QUESTIONS["ac22c780"] = {f"{r['company']}/{r['question']}": (r["coverage"], "Human-approved", r["comment"])
                             for r in human if r["question"] not in {"Q_CA_001", "Q_CL_001"}}
    out = {"methodology": "METHODOLOGY.zh-TW.md", "status": "Provisional",
           "claim_scoring_status": "AI-assisted (Claude), pending project developer confirmation", "runs": {}}
    for run, folder in RUNS.items():
        card = json.loads((EX / folder / "scorecard.json").read_bytes())
        q = apply_na(QUESTIONS[run], run == "ac22c780")
        tally = {k: sum(v[0] == k for v in q.values()) for k in ("✓", "△", "✗", "N/A")}
        scored = len(q) - tally["N/A"]
        out["runs"][run] = {
            "runtime_fingerprint": card.get("runtime_tree_sha256", run), "output": f"experiments/{folder}",
            **score_run(run),
            "questions_narrative": {k: {"result": v[0], "status": v[1], "note": v[2]} for k, v in q.items()},
            "narrative_tally": {k: f"{v}/{scored}" for k, v in tally.items() if k != "N/A"} | {"N/A": f"{tally['N/A']}/{len(q)}"},
            "narrative_coverage": f"{tally['✓'] + tally['△']}/{scored}",
            "objective": "6/6 (human-approved values for ac22c780; same structured path in ddeed15d)",
            "wrong_authorizations": 0,
            "missed_authorizations": 1 if run == "ddeed15d" else 0,
            "from_scorecard": {k: card.get(k) for k in ("financial_values", "anchored", "signal_judgement",
                                                        "requirements", "final_answer_calls", "stage_usage",
                                                        "elapsed_seconds") if k in card},
        }
    (HERE / "baseline-rescore.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for run, r in out["runs"].items():
        print(run, r["metrics"], r["narrative_tally"])


if __name__ == "__main__":
    main()
