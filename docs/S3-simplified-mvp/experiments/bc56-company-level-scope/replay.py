"""Replay saved scope decisions through authorization_role; no API calls."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "scripts"))
from s3_scope import authorization_role

cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]
out, tally = [], {"fixed": 0, "still_missed": 0, "wrong_authorization": 0, "correct_reject": 0, "changed_keep": 0}
for c in cases:
    role, reason = authorization_role({"section_path": c["section_path"]}, {"quote": c["quote"], "support": "direct"},
                                      "consolidated", {}, regional_revenue=c["question"] == "Q_REV_001")
    if c["expected"] == "authorize":
        key = "fixed" if role else "still_missed"
    elif c["expected"] == "reject":
        key = "wrong_authorization" if role else "correct_reject"
    else:
        key = "changed_keep" if (role is None) != (c["recorded_role"] is None) else None
    if key: tally[key] += 1
    out.append({"id": c["id"], "question": c["question"], "expected": c["expected"], "role": role, "reason": reason, "outcome": key})
(HERE / "replay.json").write_text(json.dumps({"tally": tally, "rows": out}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(tally))
for r in out:
    if r["outcome"] in ("still_missed", "wrong_authorization", "changed_keep"): print(r)
