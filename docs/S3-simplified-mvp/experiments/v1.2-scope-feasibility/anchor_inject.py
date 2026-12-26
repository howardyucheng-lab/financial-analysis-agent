"""Stress test for the number anchor: every passage of 29 filings against six question metrics.
Kept: the printed amounts match the consolidated change, or match current and prior with two different amounts."""
import json, sys, collections
from concurrent.futures import ProcessPoolExecutor
import anchor as A, common as C


def strong(text, row):
    cur, pri, chg = row.get("cur"), row.get("prior"), row.get("change")
    am = A.amounts(text); near = lambda v: {a for a, tol in am if v and abs(abs(v) - a) <= tol}
    c, p, d = near(cur), near(pri), near(chg)
    return "change+level" if d and (c or p) else "current+prior" if c and p and len(c | p) > 1 else "change" if d else None


def one(t):
    import candidate as K
    sys.path.insert(0, str(C.EXP / "v1.2-authorization-replay"))
    from s3_scope import filing_scope_definitions
    html = C.html(t, True); f = A.facts(html); cur, pri = A.periods(f); tab, dim = A.table(f, cur, pri), A.table(f, cur, pri, True)
    docs, defs, out = K.paths(html, C.FILING), filing_scope_definitions(html), []
    for d in docs:
        for q, con in A.METRIC.items():
            s = {c: strong(d["text"], row) for (c, _), row in tab.items() if c in con and strong(d["text"], row)}
            if not s: continue
            loc = [[list(map(list, dd)), strong(d["text"], row)] for (c, dd), row in dim.items() if c in con and strong(d["text"], row)]
            r = K.ORIGINAL_ROLE(d, {"quote": d["text"], "support": "direct"}, "consolidated", defs)
            out.append({"t": t, "q": q, "id": d["id"][-5:], "match": s, "local": loc[:4], "s0": r, "cause": bool(A.CAUSE.search(d["text"])), "path": d["section_path"], "text": d["text"]})
    return t, cur, pri, sorted({c for (c, _) in tab if any(c in v for v in A.METRIC.values())}), len(docs), out


if __name__ == "__main__":
    al = [t for g in C.GROUPS.values() for t in g]; res = []
    with ProcessPoolExecutor(6) as ex:
        for t, cur, pri, con, n, out in ex.map(one, al):
            res += out; print(t, cur, pri, n, "matched", len(out), "causal", sum(x["cause"] for x in out), "missing metrics", [q[2:5] for q, v in A.METRIC.items() if not set(v) & set(con)])
    json.dump(res, open(A.HERE / "anchor-inject.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(res), collections.Counter((x["cause"], bool(x["s0"][0]), bool(x["local"])) for x in res))
