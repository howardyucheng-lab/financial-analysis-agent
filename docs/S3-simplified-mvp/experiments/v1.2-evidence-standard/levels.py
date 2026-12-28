"""Passage level and question level effect of each scheme, for a set of A-D labels. Offline; reads impact.json.
python levels.py [labels.json]   (default: labels-suggested.json)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
rows, given = read(HERE / "impact.json"), read(sys.argv[1] if len(sys.argv) > 1 else HERE / "labels-suggested.json"); label = {**given["others"], **given["disputed"]}
times = lambda key, scheme: len(rows.get(key.split()[0], {}).get(key.split()[1], {}).get(scheme, []))
missing = [f"{q} {p}" for q, ps in rows.items() for p in ps if f"{q} {p}" not in label]; assert not missing, missing
out = {"passages": {}, "questions": {}}
for scheme in ("today", "scope", "basis"):
    out["passages"][scheme] = {x: {"of": sum(v == x for v in label.values()), "accepted_twice": [k for k, v in label.items() if v == x and times(k, scheme) == 2], "accepted_once": [k for k, v in label.items() if v == x and times(k, scheme) == 1]} for x in "ABCD"}
    kinds = {}
    for q in rows:
        got = {label[f"{q} {p}"] for p, s in rows[q].items() if len(s.get(scheme, [])) == 2}; once = {label[f"{q} {p}"] for p, s in rows[q].items() if s.get(scheme)}
        kinds[q] = "A or B, both answers" if got & {"A", "B"} else "A or B, one answer only" if once & {"A", "B"} else "only C or D" if once else "none"
    out["questions"][scheme] = {k: sorted(q for q, v in kinds.items() if v == k) for k in ("A or B, both answers", "A or B, one answer only", "only C or D", "none")}
(HERE / "levels.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
for s, g in out["passages"].items(): print(s, "| passages:", {x: f"{len(v['accepted_twice'])} twice, {len(v['accepted_once'])} once, of {v['of']}" for x, v in g.items() if v["of"]}, "| questions:", {k: len(v) for k, v in out["questions"][s].items()})
print({s: {k: v for k, v in q.items() if k in ("A or B, one answer only", "only C or D")} for s, q in out["questions"].items()}); print("all 23 questions counted:", {s: sum(map(len, q.values())) for s, q in out["questions"].items()})
