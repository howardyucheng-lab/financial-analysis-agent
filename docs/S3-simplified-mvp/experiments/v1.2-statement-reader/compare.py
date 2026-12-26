"""Joins reader A and reader B.  Statement detection, value extraction, accuracy and coverage are kept apart."""
import collections, json
from decimal import Decimal as D
import sr_common as C
from combine import combine
from statement_reader import METRICS
def a_values(r):
    """Engine-verified values: rows it verified itself, plus validated_facts. Two engine paths that disagree are listed."""
    out, clash = {}, []
    for k, v in r.get("rows", {}).items():
        x = {D(i[0]) for i in v if i[3] == "Verified"}
        if len(x) == 1: out[k] = [next(iter(x)), v[0][1], "row"]
        elif x: clash.append([k, [str(i) for i in x]])
    for k, v in r.get("facts", {}).items():
        if k in out and out[k][0] != D(v[0]): clash.append([k, str(out[k][0]), v[0]])
        out.setdefault(k, [D(v[0]), v[1], "fact"])
    return out, clash
def main():
    A = json.loads((C.HERE / "engine-baseline.json").read_text(encoding="utf-8")); B = json.loads((C.HERE / "reader-b.json").read_text(encoding="utf-8"))
    det = collections.Counter(); src = collections.Counter(); rows = []; tier = collections.defaultdict(collections.Counter); same = collections.Counter()
    for cid, b in B.items():
        a = A[cid]; av, clash = a_values(a)
        if clash: print("ENGINE INTERNAL CLASH", cid, clash)
        for k in ("income", "balance", "flow"):
            n = len(a.get("statements", {}).get(k, [])) if "error" not in a else None
            det[(k, "A " + ("refused" if n is None else {0: "none", 1: "unique"}.get(n, "several")), "B " + ("refused" if b["refused"] else b["statements"][k]["status"]))] += 1
        if "error" in a or b["refused"]: print(cid, "A:", a.get("error", f"{len(av)} values"), "| B:", b["refused"]); 
        ends = a["dates"] if "error" not in a else [] if b["refused"] else [p[1] for p in b["periods"]]
        if "error" not in a and not b["refused"] and {p[1] for p in b["periods"]} != set(ends): print("PERIOD DIFFERENCE", cid, ends, b["periods"])
        for m in METRICS:
            for e in ends:
                k = f"{m}|{e}"; x = av.get(k); y = b["values"].get(k); v, s, note = combine(x[0] if x else None, y, "error" in a)
                src[s] += 1; tier["with Company Facts" if a.get("company_facts") or cid.endswith(("2025", "2026")) else "HTML only"][s] += 1
                if x and y and y.get("value") is not None: same[("equal" if D(y["value"]) == x[0] else "DIFFERENT", y["status"])] += 1
                rows.append({"case": cid, "metric": m, "end": e, "engine": str(x[0]) if x else None, "engine_concept": x[1] if x else None, "fallback": y and y.get("value"), "fallback_status": y and y["status"], "fallback_reason": y and y["reason"], "concept": y and y.get("concept"), "label": y and y.get("label"), "cell": y and y.get("cell"), "near": y and y.get("near"), "company_facts": y and y.get("company_facts"), "combined": str(v) if v is not None else None, "source": s, "note": note})
    json.dump(rows, open(C.HERE / "comparison.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print("\nDETECTION"); [print("  ", *k, n) for k, n in sorted(det.items())]
    print("SOURCES", dict(src)); print("BY TIER", {k: dict(v) for k, v in tier.items()}); print("BOTH HAVE A VALUE", dict(same))
    print("CONFLICTS"); [print("  ", r["case"], r["metric"], r["end"], r["note"], "|", r["label"], r["engine_concept"], r["concept"]) for r in rows if r["source"] == "conflict_review"]
    ch = [r for r in rows if r["engine"] and r["source"] != "conflict_review" and D(r["combined"]) != D(r["engine"])]; print("ENGINE VALUES CHANGED", len(ch))
    rec = collections.defaultdict(list); [rec[r["case"]].append(r["metric"] + r["end"][:4]) for r in rows if r["source"] == "fallback_recovered"]; print("RECOVERED", sum(map(len, rec.values()))); [print("  ", k, v) for k, v in rec.items()]
    only = collections.Counter((r["case"], r["fallback_reason"]) for r in rows if r["source"] == "engine_only"); print("ENGINE ONLY", dict(only))
    print("REVIEW"); [print("  ", r["case"], r["metric"], r["end"][:4], r["note"], r["cell"] or "", r["label"] or r["near"]) for r in rows if r["source"] == "review_item"]
if __name__ == "__main__": main()
