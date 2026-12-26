"""Fallback replay: the engine runs unchanged; only when its own search has no unique statement is reader B's table supplied.  python replay.py
Then every engine check runs on that table as usual."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import sr_common as C, engine_baseline as EB
def run(case):
    from statement_reader import Reader
    r = Reader(C.case_html(case)); used = {}
    def statements(original, soup):
        unique, matches = original(soup)
        if r.refused: return unique, matches
        for k, s in r.statements.items():
            if len(matches[k]) == 1 or s["status"] != "unique": continue
            t = s["tables"][0]
            if matches[k] and t not in matches[k]: continue                       # several engine candidates: B may only point at one of them
            used[k] = [list(matches[k]), t]; matches = {**matches, k: [t]}; unique = {**unique, k: (t, dict(enumerate(soup.find_all("table"), 1))[t])}
        return unique, matches
    cid, out = EB.run(case, statements=statements); out["fallback_used"] = used; return cid, out
if __name__ == "__main__":
    cs = C.cases(); cs.sort(key=lambda c: -len(C.case_html(c))); res = {}
    with ProcessPoolExecutor(14) as ex:
        for cid, r in ex.map(run, cs): res[cid] = r
    json.dump(res, open(C.HERE / "replay.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    A = json.loads((C.HERE / "engine-baseline.json").read_text(encoding="utf-8")); same = []
    for cid in sorted(res):
        a, b = A[cid], json.loads(json.dumps(res[cid])); used = b.pop("fallback_used")
        if a == b: same.append(cid); print("identical", cid, "fallback used" if used else "") if used else None; continue
        lost = [k for k in a.get("facts", {}) if b["facts"].get(k) != a["facts"][k]] + [k for k, v in a.get("rows", {}).items() if any(x[3] == "Verified" and x not in b["rows"].get(k, []) for x in v)]
        print(cid, "USED", used, "| facts", len(a["facts"]), "->", len(b["facts"]), "| rows", len(a["rows"]), "->", len(b["rows"]), "| basis", a["basis"], "->", b["basis"], "| OCF", a["ocf_reconciliation"], "->", b["ocf_reconciliation"], "| R1", {q: [a["requirements"][q], b["requirements"][q]] for q in a["requirements"] if a["requirements"][q] != b["requirements"][q]}, "| LOST", lost)
        print("     new facts", {k: v[0] for k, v in b["facts"].items() if k not in a["facts"]}, "new rows", {k: v for k, v in b["rows"].items() if k not in a["rows"]})
    print("IDENTICAL", len(same), same)
