"""Post-hoc (not preregistered): replace each retrieved standalone heading with the next paragraph of its section.

Keeps 15 candidates: if the next paragraph is already present or absent, the slot goes to the next vector rank.
Run after run.py; reads the same corpora, cached vectors and frozen labels.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], "noop"]
import run as R  # noqa: E402


def d3(full, docs, pos):
    out, present = [], set()
    for r in full:
        if len(out) == R.TOP:
            break
        p = r["passage"]
        if R.is_heading(p):
            i = pos[p["id"]] + 1
            if i < len(docs) and docs[i].get("section_path") == p.get("section_path"):
                p = {**docs[i], "retrieval_method": "heading_to_next", "seed_id": p["id"]}
            else:
                continue
        if p["id"] in present:
            continue
        present.add(p["id"])
        out.append(p)
    return out


frozen = R.read(HERE / "labels.frozen.json")
res = {}
for name, spec in R.corpora().items():
    docs = R.app["paragraphs"](spec["html"], spec["filing"])
    docv, qv, _ = R.vectors_for(name, spec, docs, None)
    pos = {d["id"]: n for n, d in enumerate(docs)}
    for qid in spec["queries"]:
        full = R.app["deduplicate_ranked"](R.app["rank_passages"](docs, docv, qv[qid], top_k=len(docs)), top_k=len(docs))
        x = d3(full, docs, pos)
        gold = frozen[name].get(qid, [])
        res[f"{name}/{qid}"] = {**R.metrics(x, gold), "in": {g["id"]: any(d["id"] == g["id"] for d in x) for g in gold},
                                "substituted": [d["seed_id"] + " -> " + d["id"] for d in x if d.get("retrieval_method") == "heading_to_next"]}
(HERE / "posthoc-heading.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
