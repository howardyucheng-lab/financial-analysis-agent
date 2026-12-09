"""BC-62 diagnosis: which financial metric does each causal lead-in name, and which passages does it govern?

Offline; no API calls. Scans every passage of eight saved filings (not only retrieved candidates), using the
BC-58 trigger and stop rules, and a closed metric lexicon. Also lists every saved question record in which a
governed passage reached the models, by any route (Top 15 or context expansion). Writes diagnosis.json.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402
from s3_context_expansion import FOOTNOTE, LOCAL_SCOPE_TERM, MAX_FOLLOWING, TOPIC_HEADER, is_trigger  # noqa: E402

FILINGS = {"MDLZ": "final-e2e/live-MDLZ", "UNP": "final-e2e/live-UNP", "ORCL": "final-e2e/live-ORCL",
           "SHW": "final-e2e/live-SHW", "VZ": "final-e2e/live-VZ",
           "SBUX": "bc56-company-level-scope/sbux-rerecord/live-01",
           "PEP": "pep-one-click-candidate-acceptance/live-01", "KO": "ko-e2e-retrieval-evaluation/live-01"}
# Closed lexicon, most specific first; each match is removed before the next pattern runs.
METRICS = [
    ("adjusted_operating_income", r"adjusted operating (?:income|profit)"),
    ("operating_margin", r"operating (?:income |profit )?margin"),
    ("gross_margin", r"gross (?:profit )?margin"),
    ("net_margin", r"net (?:income |profit )?margin"),
    ("operating_income", r"operating (?:income|profit)|income from operations"),
    ("gross_profit", r"gross profit"),
    ("net_income", r"net (?:income|earnings|loss)"),
    ("operating_cash_flow", r"cash (?:provided by|from|generated (?:by|from)) operat\w+ activities|operating cash flows?"),
    ("revenue", r"(?:net |operating |total )?revenues?|net sales"),
    ("sga", r"selling, general and administrative expenses?"),
    ("effective_tax_rate", r"effective (?:income )?tax rate"),
    ("interest_expense", r"interest expense"),
]


def metrics_named(text):
    found, rest = [], text
    for name, pattern in METRICS:
        rx = re.compile(rf"\b(?:{pattern})\b", re.I)
        if rx.search(rest):
            found.append(name)
            rest = rx.sub(" ", rest)
    return found


def lead_sentence(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
    return parts[-1]


def governed(docs, i):
    out, position, seen = [], i + 1, 0
    trigger = docs[i]
    while position < len(docs) and seen < MAX_FOLLOWING:
        doc = docs[position]
        position += 1
        if doc.get("section_path") != trigger.get("section_path"):
            break
        if FOOTNOTE.match(doc["text"]):
            continue
        if TOPIC_HEADER.match(doc["text"]) or LOCAL_SCOPE_TERM.search(doc["text"][:60]):
            break
        seen += 1
        out.append(doc)
    return out


def main():
    data = {"filings": {}, "records_with_governed_passages": []}
    governed_ids = {}
    for t, rel in FILINGS.items():
        d = EX / rel
        filing = json.loads((d / "structured.json").read_bytes())["filing"]
        docs = app.paragraphs((d / f"{t}.html").read_text(encoding="utf-8-sig"), filing)
        triggers = []
        for i, doc in enumerate(docs):
            if not is_trigger(doc):
                continue
            lead = metrics_named(lead_sentence(doc["text"]))
            rows = [{"id": g["id"], "own_metrics": metrics_named(g["text"]), "start": g["text"][:110]} for g in governed(docs, i)]
            for r in rows:
                governed_ids[r["id"]] = {"trigger": doc["id"], "lead_metrics": lead}
            triggers.append({"id": doc["id"], "lead_sentence": lead_sentence(doc["text"])[:300], "lead_metrics": lead,
                             "section_path": doc.get("section_path"), "governed": rows})
        data["filings"][t] = {"passages": len(docs), "triggers": triggers}
    for f in sorted(EX.glob("**/Q_*.json")):
        try:
            r = json.loads(f.read_bytes())
        except ValueError:
            continue
        if not isinstance(r, dict) or "candidates" not in r:
            continue
        top = {x["id"] for x in r.get("top15_scores") or []}
        hits = []
        for c in r["candidates"]:
            if c["id"] in governed_ids:
                auth = [(a["role"], a["reason"]) for a in r.get("scope_authorization") or [] if a["id"] == c["id"]]
                hits.append({"id": c["id"], "route": c.get("retrieval_method") or ("top15" if c["id"] in top or not top else "candidate"),
                             **governed_ids[c["id"]], "python": auth})
        if hits:
            data["records_with_governed_passages"].append({"record": f.relative_to(EX).as_posix(), "question": f.stem, "hits": hits})
    (HERE / "diagnosis.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for t, v in data["filings"].items():
        print(t, v["passages"], "passages;", len(v["triggers"]), "lead-ins")
        for tr in v["triggers"]:
            print("   ", tr["id"][-5:], tr["lead_metrics"], "|", [(g["id"][-5:], g["own_metrics"]) for g in tr["governed"]],
                  "|", tr["lead_sentence"][:120])
    print("records with governed passages:", len(data["records_with_governed_passages"]))
    for r in data["records_with_governed_passages"]:
        print("  ", r["record"], [(h["id"][-5:], h["route"], h["python"]) for h in r["hits"]])


if __name__ == "__main__":
    main()
