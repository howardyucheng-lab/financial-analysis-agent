"""Extract prototype data from saved S3 runs (read-only; public SEC data and saved model output).

Usage (repo root): python docs/S3-simplified-mvp/productization/prototype/extract_prototype_data.py
Writes prototype/prototype-data.json. Uses the existing report composer helpers for value formatting and
period labels, so the prototype shows what the engine wrote; no signal is recomputed.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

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


TRANS = str.maketrans({" ": " ", "’": "'", "‘": "'", "“": '"', "”": '"'})


def filing_index(raw):
    """Whitespace-normalised filing text plus (position, element id) pairs, for locating cited passages."""
    out, ids, last_space = [], [], True
    for m in re.finditer(r"<[^>]+>|[^<]+", raw):
        tok = m.group(0)
        if tok.startswith("<"):
            found = re.search(r'\sid="([^"]+)"', tok)
            if found:
                ids.append((len(out), found.group(1)))
            if re.match(r"</?(div|p|tr|td|br|li|h\d)\b", tok, re.I) and not last_space:
                out.append(" ")
                last_space = True
            continue
        for ch in html.unescape(tok).translate(TRANS):
            if ch.isspace():
                if not last_space:
                    out.append(" ")
                last_space = True
            else:
                out.append(ch)
                last_space = False
    return "".join(out), ids


def passage_link(filing_url, index, passage):
    """Link to a cited passage: nearest preceding element id plus a text fragment of its opening words.

    Display-only. If the passage cannot be located uniquely, return the plain filing URL."""
    text, ids = index
    words = re.sub(r"\s+", " ", (passage or "").translate(TRANS)).strip().split(" ")
    for n in range(8, min(len(words), 24) + 1, 4):
        prefix = " ".join(words[:n])
        if text.count(prefix) == 1:
            pos = text.index(prefix)
            anchor = next((i for p, i in reversed(ids) if p <= pos), "")
            fragment = quote(prefix, safe="").replace("-", "%2D")
            return f"{filing_url}#{anchor}:~:text={fragment}", True
    return filing_url, False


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
    filing_url = report["filing"]["source_url"]
    index = filing_index((folder / f"{ticker}.html").read_text(encoding="utf-8", errors="replace"))
    spans = {c["id"]: c["spans"][0] for q in report["questions"] for c in q["evidence_cards"] if c["spans"]}
    link = lambda pid: passage_link(filing_url, index, spans.get(pid))  # noqa: E731
    questions = []
    for q in report["questions"]:
        cards = []
        for card in q["evidence_cards"]:
            roles = sorted({f"{r['stage'].upper()}: {composer.support_role(r) or r.get('reason') or '-'}"
                            for r in card["records"]})
            reasons = sorted({r.get("reason") for r in card["records"] if r.get("reason")})
            cards.append({"state": card["state"], "id": card["id"], "section": " > ".join(card["section_path"]),
                          "quote": clean(card["spans"][0])[:320] if card["spans"] else "", "roles": roles,
                          "reasons": reasons, "url": link(card["id"])[0], "located": link(card["id"])[1]})
        questions.append({
            "id": q["question_id"], "q": q["question"], "signals": q["signal_ids"], "status": q["display_status"],
            "findings": [{"label": f["label"], "period": composer.period_text(f.get("period"), fiscal),
                          "value": " ".join(composer.formatted(f.get("value"), f.get("unit"))),
                          "src": (f.get("source_urls") or [""])[0]} for f in q["verified_findings"]],
            "explanations": [{"claim": clean(e["claim"]["claim"]), "src": e["sources"][0]["id"],
                              "url": link(e["sources"][0]["id"])[0], "located": link(e["sources"][0]["id"])[1]}
                             for e in q["authorized_explanations"]],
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
