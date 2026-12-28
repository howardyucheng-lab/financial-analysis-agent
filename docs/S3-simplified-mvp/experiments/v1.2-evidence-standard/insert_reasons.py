"""Fills the marker in ANALYSIS.zh-TW.md with the second model's own words on the eight passages, copied from the saved answers. Offline."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); saved = {(a["case"], a["replicate"]): a for a in read(HERE.parent / "v1.2-scope-review-validation/results.json")["answers"]}
CASES = [("SBUX25-revenue", "p0279"), ("SBUX25-revenue", "p0280"), ("SBUX25-operating-income", "p0273"), ("DVN-cash-flow", "p0281"), ("CF-operating-income", "p0380"), ("CF-operating-income", "p0418"), ("CF-operating-income", "p0423"), ("UNP-cash-flow", "p0212")]
out = ["| 案例 | 次 | 支持 | 期間相符 | 範圍 | 說的是哪個數字 | 理由（原文） |", "|---|---|---|---|---|---|---|"]
for no, (case, p) in enumerate(CASES, 1):
    for k in (1, 2):
        for c in saved[case, k]["second_model"][p]: out.append(f"| {no} {p} | {k} | {c['support']} | {'是' if c['period_matches'] else '否'} | {c['scope']} | `{c['basis']}` | {c['reason']} |")
f = HERE / "ANALYSIS.zh-TW.md"; t = f.read_text(encoding="utf-8"); assert t.count("<!--REASONS-->") == 1; f.write_text(t.replace("<!--REASONS-->", "\n".join(out)), encoding="utf-8", newline="\n"); print(len(out) - 2, "answers copied")
