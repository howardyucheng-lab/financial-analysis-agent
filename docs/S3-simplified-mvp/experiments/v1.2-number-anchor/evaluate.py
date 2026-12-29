"""Runs the frozen rule on the six rule-specific validation filings and joins it with labels made beforehand.
Refuses to run unless labels-validation.json has the hash written in LABELS.sha256. Every paragraph is scanned, so an
accepted passage outside the population is also listed.   python evaluate.py"""
import collections, hashlib, json, re
from concurrent.futures import ProcessPoolExecutor

import na_common as C
def one(t):
    import anchor_rule as R, candidate as K
    from s3_scope import filing_scope_definitions
    from s3_metric_alignment import metric_check
    from s3_accounting_basis import basis_check
    from replay_anchor import anchored_role
    G = K.G; h = C.validation_html(t); f = R.Filing(h); docs = G["paragraphs"](h, C.P.FILING); defs = filing_scope_definitions(h); gov = G["metric_governance"](docs)
    meta = {"target": {"status": "verified", "fiscal_year": f.year, "period_end": f.cur}, "prior": {"status": "verified", "fiscal_year": f.prior_year, "period_end": f.prior}}; out = []
    def final(role, q, d):
        if G["prior_only_disclosure"](d["text"], meta): return None
        role = metric_check(role, q, d["id"], d["text"], gov)[0]
        return basis_check(role, d["text"], d["section_path"], {"status": "unknown"})[0] if q == "Q_NET_001" else role
    for d in docs:
        for q in R.METRIC:
            r = R.scope(d["text"], d["text"], q, f, d["section_path"]); c = R.cause_check(d["text"], r); link = {"quote": d["text"], "support": "direct"}
            kw = {"regional_revenue": q == "Q_REV_001"}; e = K.ORIGINAL_ROLE(d, link, "consolidated", defs, **kw); n = anchored_role(f, q, ("LEVELS", "CHANGE"), K.ORIGINAL_ROLE, d, link, "consolidated", defs, **kw)
            out.append([t, d["id"], q, r["status"], r["reason"], c[0], c[1], e[1], bool(final(e[0], q, d)), n[1], bool(final(n[0], q, d)), r.get("concept"), r.get("sentence"), r.get("amounts")])
    info = {"period": [f.cur, f.prior, f.year], "combined": f.combined, "issues": f.issues, "ambiguous": sorted(f.ambiguous), "tables": {k: len(v) for k, v in f.statements.items()}, "facts": {k: {c: [str(r["cur"]), str(r["prior"])] for c, r in v.items()} for k, v in f.rows.items()}, "members": sorted(f.members)}
    return t, info, out, {d["id"]: [d["text"], d["section_path"]] for d in docs}
if __name__ == "__main__":
    raw = (C.HERE / "labels-validation.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == (C.HERE / "LABELS.sha256").read_text().split()[0], "labels changed after they were frozen"
    lab = {(x["t"], x["id"], x["q"]): x for x in json.loads(raw)}; res = {}; info = {}; text = {}
    with ProcessPoolExecutor(6) as ex:
        for t, i, out, tx in ex.map(one, C.VALIDATION): info[t] = i; res.update({(r[0], r[1], r[2]): r for r in out}); text.update({(t, k): v for k, v in tx.items()})
    print({t: (i["period"], i["combined"], i["issues"], i["ambiguous"], i["tables"], sorted(i["facts"])) for t, i in info.items()})
    pop = collections.Counter(); rec = collections.Counter(); why = collections.Counter()
    for k, x in lab.items():
        r = res[k]; g = (x["scope"], x["cause"]); pop[g] += 1; rec[(g, r[3])] += 1
        if x["scope"] == "company" and not r[3]: why[(x["cause"], r[4])] += 1
    print("population", dict(pop)); print("by label and strength"); [print("  ", g, {s or "refused": rec[(g, s)] for s in ("LEVELS", "CHANGE", None)}) for g in sorted(pop)]
    print("refusal reasons for company claims", dict(why))
    acc = [(k, r) for k, r in res.items() if r[3]]
    print("accepted", len(acc), collections.Counter(r[3] for _, r in acc), "outside population", sum(k not in lab for k, _ in acc))
    comp = [k for k, x in lab.items() if x["scope"] == "company" and x["cause"] == "yes"]
    print("company claims with a cause:", len(comp), "engine", sum(res[k][8] for k in comp), "engine+anchor", sum(res[k][10] for k in comp), "cause screen agrees", sum(res[k][5] for k in comp if res[k][3]))
    bad = [k for k, x in lab.items() if x["scope"] != "company" or x["cause"] != "yes"]
    print("other rows:", len(bad), "engine", sum(res[k][8] for k in bad), "engine+anchor", sum(res[k][10] for k in bad))
    json.dump({"info": info, "accepted": [r + [text[(r[0], r[1])][0], k in lab, lab.get(k, {}).get("scope"), lab.get(k, {}).get("cause")] for k, r in acc],
               "rows": [res[k] + [x["scope"], x["cause"]] for k, x in lab.items()]}, open(C.HERE / "results.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
