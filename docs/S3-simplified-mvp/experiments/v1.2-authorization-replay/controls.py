"""Records whose saved decisions the current engine does not reproduce (older engine versions): compare the
current baseline with the candidate, and check the historical false-authorization spans explicitly."""
import json
from pathlib import Path
import replay as R

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "replay-results.json").read_text(encoding="utf-8"))
FA = {"final-e2e/live-VZ/Q_NET_001.json": "p0263", "bc61-final-e2e/live-MDLZ/Q_REV_001.json": "p0349"}
out = []
for row in d["rows"]:
    if row["R0_reproduced"]:
        continue
    p = R.EXP / row["record"]
    saved, base, _, _ = R.replay(p, candidate=False)
    _, cand, log, _ = R.replay(p, candidate=True)
    b, c, s = R.decisions(base), R.decisions(cand), R.decisions(saved)
    item = {"record": row["record"], "saved": s, "current_baseline": b, "candidate": c,
            "candidate_changes_vs_current": [y for x, y in zip(b, c) if x != y], "candidate_log": log,
            "saved_vs_current": {"saved_only": [x for x in s if x not in b], "current_only": [x for x in b if x not in s]}}
    if row["record"] in FA:
        tag = FA[row["record"]]
        item["false_authorization_control"] = {"span": tag,
            "saved": [x for x in s if x[0].endswith(tag)], "current": [x for x in b if x[0].endswith(tag)],
            "candidate": [x for x in c if x[0].endswith(tag)]}
    out.append(item)
    print(row["record"], "changes:", item["candidate_changes_vs_current"], item.get("false_authorization_control", ""))
(HERE / "control-results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
