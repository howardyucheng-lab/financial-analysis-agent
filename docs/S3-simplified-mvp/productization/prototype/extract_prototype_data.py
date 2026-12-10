"""Extract prototype data from saved S3 runs (read-only; public SEC data and saved model output).

Usage (repo root): python docs/S3-simplified-mvp/productization/prototype/extract_prototype_data.py
Writes prototype/prototype-data.json. Uses the existing report composer helpers for value formatting and
period labels, so the prototype shows what the engine wrote; no signal is recomputed.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import s3_report_composer as composer  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
RUNS = {
    "MDLZ": {"path": EX / "bc62-mdlz-e2e-attempt2/live-MDLZ", "runtime": "da2f8ed9",
             "note": "Cached Demo run (Final Composite Evaluation). Single-signal questions."},
    "SBUX": {"path": EX / "bc56-company-level-scope/sbux-rerecord/live-01", "runtime": "ac22c780",
             "note": "Saved run used by the LangGraph equivalence test on 382dd147. Contains multi-signal questions."},
}


def clean(text):
    return (text or "").replace("�V", "—").replace(" ", " ")


def run_data(ticker, spec):
    folder = spec["path"]
    read = lambda name: json.loads((folder / name).read_bytes())  # noqa: E731
    report = read("composer/investigation-report.json")
    screening = read("screening.json")
    fiscal = report["fiscal_metadata"]
    signals = {s["name"]: {"name": s["name"], "status": s["status"], "rule": s.get("rule") or {},
                           "values": s.get("values") or {}, "missing": s.get("missing") or []}
               for s in screening["screening"]["signals"]}
    company = next((f.get("company") for f in screening.get("selected_facts") or [] if f.get("company")), ticker)
    questions = []
    for q in report["questions"]:
        cards = []
        for card in q["evidence_cards"]:
            roles = sorted({f"{r['stage'].upper()}: {composer.support_role(r) or r.get('reason') or '-'}"
                            for r in card["records"]})
            reasons = sorted({r.get("reason") for r in card["records"] if r.get("reason")})
            cards.append({"state": card["state"], "id": card["id"], "section": " > ".join(card["section_path"]),
                          "quote": clean(card["spans"][0])[:320] if card["spans"] else "", "roles": roles,
                          "reasons": reasons})
        questions.append({
            "id": q["question_id"], "q": q["question"], "signals": q["signal_ids"], "status": q["display_status"],
            "findings": [{"label": f["label"], "period": composer.period_text(f.get("period"), fiscal),
                          "value": " ".join(composer.formatted(f.get("value"), f.get("unit"))),
                          "src": (f.get("source_urls") or [""])[0]} for f in q["verified_findings"]],
            "explanations": [{"claim": clean(e["claim"]["claim"]), "src": e["sources"][0]["id"],
                              "url": e["sources"][0].get("source_url")} for e in q["authorized_explanations"]],
            "cards": cards,
            "reqs": [{"id": r["requirement_id"], "desc": r["description"],
                      "status": (r.get("llm_evaluation") or {}).get("status")} for r in q["requirements"]],
            "gaps": [g.get("reason") if isinstance(g, dict) else g
                     for g in q["limitations_follow_up"]["information_gaps"]],
        })
    return {"ticker": ticker, "company": company, "runtime": spec["runtime"], "note": spec["note"],
            "filing": report["filing"],
            "fiscal": {k: {"fy": v.get("fiscal_year"), "end": v.get("period_end")} for k, v in fiscal.items()},
            "signals": signals, "counts": screening["screening"]["counts"], "questions": questions}


if __name__ == "__main__":
    out = {t: run_data(t, s) for t, s in RUNS.items()}
    target = Path(__file__).resolve().parent / "prototype-data.json"
    target.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for t, d in out.items():
        print(t, len(d["questions"]), [(q["id"], q["signals"]) for q in d["questions"] if len(q["signals"]) > 1])
