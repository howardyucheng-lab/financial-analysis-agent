"""CF, DVN, SHW: reader A, reader B and the combined result against the hand-copied printed statements (truth.json, hashed before reader B existed)."""
import collections, hashlib, json
from decimal import Decimal as D
import sr_common as C
def main():
    raw = (C.HERE / "truth.json").read_bytes(); assert hashlib.sha256(raw).hexdigest() == (C.HERE / "TRUTH.sha256").read_text().split()[0]
    T = json.loads(raw); rows = {(r["case"], r["metric"], r["end"]): r for r in json.loads((C.HERE / "comparison.json").read_text(encoding="utf-8"))}; out = {}
    ends = {c: sorted({k[2] for k in rows if k[0] == c}, reverse=True) for c in T}
    for c, ms in T.items():
        n = {w: collections.Counter() for w in ("engine", "fallback", "combined")}
        for m, t in ms.items():
            for i, e in enumerate(ends[c]):
                r = rows[c, m, e]; kind = "not_reported" if t is None else "needs_definition" if t[i].startswith("?") else "listed"
                got = {"engine": r["engine"], "fallback": r["fallback"] if r["fallback_status"] == "verified" else None, "combined": r["combined"]}
                for w, v in got.items():
                    if kind == "listed": n[w]["correct" if v is not None and D(v) == D(t[i]) * 10**6 else "WRONG" if v is not None else "missing"] += 1
                    else: n[w][f"{kind}: " + ("not filled" if v is None else "FILLED")] += 1
                if kind != "listed" or got["combined"] is None: print("  ", c, m, e[:4], kind, "printed", t and t[i], "->", got["combined"], "|", r["source"], r["fallback_reason"])
        out[c] = {w: dict(v) for w, v in n.items()}; print(c, out[c])
    json.dump(out, open(C.HERE / "truth-check.json", "w", encoding="utf-8"), indent=1)
if __name__ == "__main__": main()
