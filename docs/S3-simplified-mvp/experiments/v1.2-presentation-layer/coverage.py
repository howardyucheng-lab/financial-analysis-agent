"""How often a printed total can be split into its printed lines, over the 34 comparable filings of Layer 1.  python coverage.py"""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from statement_lines import HERE, EXP, printed
import footing as F
SKIP = {"ED", "FE", "WMB", "TKO"}


def one(case):
    import sr_common as C
    from statement_reader import Reader
    r = Reader(C.case_html(case)); out = {}
    if r.refused: return case[0], {"refused": r.refused}
    B = json.loads((EXP / "v1.2-statement-reader/reader-b.json").read_text(encoding="utf-8"))[case[0]]["values"]; e = r.ends[0]
    at = lambda m: B.get(f"{m}|{e}", {}).get("row") if B.get(f"{m}|{e}", {}).get("status") in ("verified", "review") else None
    rev, oi, ni = at("revenue"), at("operating_income"), at("net_income")
    for m, kind, stop in (("operating_income", "income", (rev,)), ("net_income", "income", (oi, rev)), ("operating_cash_flow", "flow", None), ("current_assets", "balance", None), ("current_liabilities", "balance", None)):
        row = at(m)
        if row is None or len(r.face[kind]) != 1: out[m] = "no_verified_total"; continue
        rows = [{"row": x["row"], "label": x["label"], "printed": printed(x), "facts": [{"unit": f["unit"], "own_company": f["cik"] == r.cik} for f in x["facts"]]} for x in r.face[kind][0] if x["facts"] or printed(x)]
        node, why = F.income_tree(rows, row) if kind == "income" else F.flat_sum(rows, row)
        if node:
            ls = F.lines(node, tuple(x for x in stop if x)) if stop else node.parts
            assert all(sum(s * p.vec[i] for s, p in ls) == node.vec[i] for i in range(len(node.vec)))
        out[m] = why
    return case[0], out


if __name__ == "__main__":
    import sr_common as C
    cs = [c for c in C.cases() if c[1] not in SKIP]; cs.sort(key=lambda c: -len(C.case_html(c)))
    with ProcessPoolExecutor(12) as ex: res = dict(ex.map(one, cs))
    n = {m: dict(collections.Counter(v.get(m) for v in res.values())) for m in ("operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities")}
    json.dump({"filings": len(res), "counts": n, "by_filing": res}, open(HERE / "coverage.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res), json.dumps(n, indent=1)); [print(k, v) for k, v in sorted(res.items())]
