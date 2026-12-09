"""Compare reconciliation before (ac22c780) and after BC-57 on six saved filings; no API calls."""
import importlib.util, json, sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; EX = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import s3_reconciliation as new
spec = importlib.util.spec_from_file_location("old", sys.argv[1]); old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
spec = importlib.util.spec_from_file_location("st", EX / "stage7-costco-holdout/prototype.py"); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
RUNS = {"UNP": "three-company-bc56-e2e/live-UNP", "MDLZ": "three-company-bc56-e2e/live-MDLZ", "ORCL": "three-company-bc56-e2e/live-ORCL",
        "SBUX": "bc56-company-level-scope/sbux-rerecord/live-01", "PEP": "pep-one-click-candidate-acceptance/live-01", "KO": "ko-e2e-retrieval-evaluation/live-01"}
out = {}
for t, rel in RUNS.items():
    d = EX / rel
    s = json.loads((d / "structured.json").read_bytes())
    cur = json.loads((d / "fiscal-metadata.json").read_bytes())["target"]["period_end"]
    html = (d / f"{t}.html").read_text(encoding="utf-8-sig")
    a, b = (m.reconciliation(html, s["filing"], cur, int(s["cik"]), st) for m in (old, new))
    def brief(x):
        r = {"status": x["status"], "reason": x.get("reason")}
        if x["status"] == "verified":
            rows = x["rows"]
            r.update(rows=len(rows), start=rows[0]["value"], ocf=rows[-1]["value"],
                     residual=str(Decimal(rows[-1]["value"]) - sum(Decimal(y["value"]) for y in rows[:-1])),
                     start_concept=x.get("start_concept"))
        return r
    ba, bb = brief(a), brief(b)
    strip = lambda x: {k: v for k, v in x.items() if k != "start_concept"}
    same = strip(bb) == strip(ba)
    out[t] = {"before": ba, "after": bb, "unchanged": same}
    print(t, "unchanged" if same else "CHANGED", bb["status"], bb.get("rows"), bb.get("residual"), (bb.get("reason") or "")[:60])
(HERE / "replay.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
