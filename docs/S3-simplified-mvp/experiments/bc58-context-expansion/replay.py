"""Before/after candidate sets for every saved question under BC-58 expansion; no API calls."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; EX = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app
from s3_context_expansion import expand
RUNS = {"MDLZ": "three-company-bc56-e2e/live-MDLZ", "UNP": "three-company-bc56-e2e/live-UNP", "ORCL": "three-company-bc56-e2e/live-ORCL",
        "SBUX": "bc56-company-level-scope/sbux-rerecord/live-01", "PEP": "pep-one-click-candidate-acceptance/live-01",
        "KO": "ko-e2e-retrieval-evaluation/live-01"}
out = {}
for t, rel in RUNS.items():
    d = EX / rel
    filing = json.loads((d / "structured.json").read_bytes())["filing"]
    docs = app.paragraphs((d / f"{t}.html").read_text(encoding="utf-8-sig"), filing)
    for q in sorted(d.glob("Q_*.json")):
        saved = json.loads(q.read_bytes()).get("candidates") or []
        if not saved: continue
        after, audit = expand(saved, docs)
        if audit:
            out[f"{t}/{q.stem}"] = {"before": [c["id"] for c in saved], "added": [c["id"] for c in after[len(saved):]], "audit": audit}
        print(t, q.stem, "added", [c["id"][-5:] for c in after[len(saved):]], "stops", [(a["stopped_at"][-5:], a["reason"]) for a in audit if "reason" in a])
(HERE / "replay.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
