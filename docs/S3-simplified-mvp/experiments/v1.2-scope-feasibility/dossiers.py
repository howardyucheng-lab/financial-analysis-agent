"""One dossier per distinct passage that a model nominated and the engine refused as unconfirmed_financial_scope."""
import json, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; PI = HERE.parent / "v1.2-parser-investigation"; sys.path.insert(0, str(PI))
import common as C, candidate as K
rows = json.load(open(PI / "replay-settings.json", encoding="utf-8")); case = collections.defaultdict(list)
for r in rows:
    for x in r["S0"]:
        if x[1] is None and x[2] == "unconfirmed_financial_scope": case[(r["ticker"], r["qid"], x[0])].append(r["record"])
out = []; docs = {}
for (t, q, i), recs in sorted(case.items()):
    run = (C.EXP / recs[0]).parent
    f = run / f"{t}.html"; key = (f if f.exists() else C.EXP / C.FILES[t]).read_bytes()
    if key not in docs: docs[key] = K.paths(key.decode("utf-8-sig"), C.FILING, True, True, True)
    ds = docs[key]; n = int(i[-4:]) - 1; quotes, sol, mini = set(), [], []
    for rec in recs:
        d = json.load(open(C.EXP / rec, encoding="utf-8"))
        for a in d.get("scope_authorization") or []:
            if a["id"] == i: quotes.add(a["quote"])
        k = [c["id"] for c in d["candidates"]].index(i) + 1
        s = (d.get("sol") or {}).get("parsed"); m = (d.get("mini") or {}).get("parsed") or {}
        if s: sol += [[s["target_basis"], c["basis"], c["support"], c["period_matches"], c["reason"][:200]] for c in s["claims"] if c["index"] == k]
        mini += [[l["role"], l["source_basis"], l["limitation"][:160]] for l in m.get("links", []) if l["evidence_index"] == k]
        assert ds[n]["text"] == next(c["text"] for c in d["candidates"] if c["id"] == i)
    out.append({"ticker": t, "qid": q, "id": i[-5:], "records": recs, "quotes": sorted(quotes), "text": ds[n]["text"], "engine_path": next(c["section_path"] for c in d["candidates"] if c["id"] == i),
                "structural_path": ds[n]["section_path"], "before": [x["text"] for x in ds[max(0, n - 2):n]], "after": [x["text"] for x in ds[n + 1:n + 2]], "sol": sol, "mini": mini})
(HERE / "dossiers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
for d in out:
    print(f"\n### {d['ticker']} {d['qid']} {d['id']} x{len(d['records'])}\nENG {d['engine_path'][1:]}\nS2  {d['structural_path'][1:]}\nQ   {d['quotes'][0][:700]}")
    if d["quotes"][0].strip() != d["text"].strip(): print("TXT", d["text"][:700])
    print("PRE", [b[-220:] for b in d["before"]]); print("SOL", d["sol"][:2], len(d["sol"])); print("MIN", d["mini"][:1])
