"""Development recall on two populations that the anchor did not select: 42 refused nominations, and the frozen human labels (rev0, plus rev1)."""
import json, collections
import na_common as C, anchor_rule as R
COMPANY = {"CF": "p0379 p0380 p0410 p0418 p0423 p0430", "RTX": "p0305 p0422 p0423", "SBUX": "p0346", "UNP": "p0212", "VZ": "p0224", "DVN": "p0281 p0287 p0289", "NVDA": "p0395"}
F = {}
def filing(t):
    if t not in F:
        h = C.dev_html(t); F[t] = (R.Filing(h), {d["id"][-5:]: d for d in C.P.engine()["paragraphs"](h, C.P.FILING)})
    return F[t]
print("== 42 refused nominations"); n = collections.Counter()
for x in json.load(open(C.EXP / "v1.2-scope-feasibility/dossiers.json", encoding="utf-8")):
    t, i = x["ticker"], x["id"][-5:]; f, _ = filing(t) if t in C.DEV else (None, None); co = i in COMPANY.get(t, "").split()
    rs = [(r := R.scope(q, x["text"], x["qid"], f), R.cause_check(q, r)[0]) for q in x["quotes"]]; best = max(rs, key=lambda y: (bool(y[0]["status"]), y[1]))
    n[("company" if co else "local", best[0]["status"], best[1])] += 1
    if co or best[0]["status"]: print("  ", t, i, x["qid"], "company" if co else "LOCAL", best[0]["status"], best[0]["reason"], best[1])
print(dict(n), "(SBUX p0346 comes from a run on another filing year; replay_anchor.py uses that filing and accepts it)")
for name in ("labels.fresh2.frozen.json", "labels.fresh2.rev1.json"):
    lab = json.load(open(C.EXP / "v1.2-retrieval-granularity/fresh2" / name, encoding="utf-8"))["labels"]; tot = collections.defaultdict(lambda: [0, 0, 0]); miss = []
    for t, q, v in [(t, q, v) for t, x in lab.items() for q, v in x.items()]:
        if q not in R.METRIC: continue
        f, ps = filing(t)
        for level in ("Direct", "Partial"):
            for i in (v.get(level) or []):
                i = (i if isinstance(i, str) else i["id"])[-5:]
                if i not in ps: continue
                r = R.scope(ps[i]["text"], ps[i]["text"], q, f, ps[i]["section_path"]); c = R.cause_check(ps[i]["text"], r)[0]
                x = tot[level.lower()]; x[0] += 1; x[1] += bool(r["status"]); x[2] += bool(c)
                if level.lower() == "direct": miss.append((t, q, i, r["status"], r["reason"], c))
    print("==", name, dict(tot)); [print("  ", *m) for m in miss] if "frozen" in name else 0
