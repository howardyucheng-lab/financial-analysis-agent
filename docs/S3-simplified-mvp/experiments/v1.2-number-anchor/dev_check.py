"""Development only (29 filings): which consolidated facts are proven, and every accepted passage."""
import json, sys, collections
from concurrent.futures import ProcessPoolExecutor
import na_common as C
def one(t):
    import anchor_rule as R
    G = C.P.engine(); h = C.dev_html(t); f = R.Filing(h); out = []; why = collections.Counter()
    for d in G["paragraphs"](h, C.P.FILING):
        for q in R.METRIC:
            r = R.scope(d["text"], d["text"], q, f, d["section_path"])
            why[r["reason"]] += 1
            if r["status"] or r["reason"] in ("ambiguous_local_match", "mixed_local_sentence", "mixed_period_sentence", "local_scope_in_claim", "local_heading", "qualified_metric", "direction_mismatch", "stated_change_conflicts", "order_mismatch", "period_mismatch"):
                out.append([t, d["id"][-5:], q, r, R.cause_check(d["text"], r), d["text"]])
    return t, {"period": [f.cur, f.prior, f.year], "combined": f.combined, "issues": f.issues, "ambiguous": sorted(f.ambiguous), "tables": {k: len(v) for k, v in f.statements.items()}, "facts": {k: {c: [str(r["cur"]), str(r["prior"])] for c, r in v.items()} for k, v in f.rows.items()}, "members": len(f.members)}, dict(why), out
if __name__ == "__main__":
    res = {}
    with ProcessPoolExecutor(6) as ex:
        for t, info, why, out in ex.map(one, sys.argv[1:] or C.DEV):
            res[t] = {"info": info, "why": why, "rows": out}; print(t, info["period"], "COMB" if info["combined"] else "", info["issues"], info["ambiguous"], info["tables"], sorted(info["facts"]), info["members"])
    json.dump(res, open(C.HERE / "dev-check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
