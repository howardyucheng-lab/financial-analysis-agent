"""How often do real segment, product or area amounts of a filing look like the consolidated ones?
Worst case: the claim does not name the segment at all. Raw = numbers only; final = the whole rule.
  python coincidence.py dev | validation"""
import json, sys, collections
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
import na_common as C, anchor_rule as R
from faults import NAME, QID, money
def one(a):
    t, val = a; f = R.Filing(C.validation_html(t) if val else C.dev_html(t)); n = collections.Counter(); hits = []
    local = dict(f.local)
    for kind, rows in f.rows.items():
        if kind not in NAME: continue
        names = {c for k, v in R.CONCEPTS.items() if k.split(":")[0] == kind.split(":")[0] for c in v[1]}; whole = {(r["cur"], r["prior"]) for r in rows.values()}
        for (c, dims), r in local.items():
            if c not in names or r["cur"] <= 0 or r["prior"] <= 0 or not r["change"] or (r["cur"], r["prior"]) in whole: continue
            v = "increased" if r["change"] > 0 else "decreased"
            for unit, dg in (("million", 0), ("billion", 1)):
                x, p, ch = (money(r[k], unit, dg) for k in ("cur", "prior", "change")); nm = NAME[kind]
                for s, text in (("LEVELS", f"Our {nm} {v} to {x} in {f.year} from {p} in {f.prior_year} due to pricing."), ("CHANGE", f"Our {nm} {v} {ch} in {f.year} compared to {f.prior_year} due to pricing.")):
                    raw = R.match_claim(R.claim_of(text), QID[kind.split(":")[0]], f, lambda k: f.rows.get(k))[0]; fin = R.scope(text, text, QID[kind.split(":")[0]], f, ["Item 7", "Results"])
                    n[(s, unit, "tried")] += 1; n[(s, unit, "raw")] += bool(raw); n[(s, unit, "final")] += bool(fin["status"])
                    if raw or fin["status"]: hits.append([t, kind, s, unit, bool(fin["status"]), fin["reason"], [list(d) for d in dims], text])
    return n, hits
if __name__ == "__main__":
    val = sys.argv[1] == "validation"; n = collections.Counter(); hits = []
    with ProcessPoolExecutor(6) as ex:
        for a, b in ex.map(one, [(t, val) for t in (C.VALIDATION if val else C.DEV)]): n.update(a); hits += b
    json.dump(hits, open(C.HERE / f"coincidence-{sys.argv[1]}.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    for s in ("LEVELS", "CHANGE"):
        for u in ("million", "billion"): print(s, u, {k: n[(s, u, k)] for k in ("tried", "raw", "final")})
    for h in [h for h in hits if h[4]][:12]: print("  FINAL", h[0], h[1], h[2], h[6], h[7][:150])
