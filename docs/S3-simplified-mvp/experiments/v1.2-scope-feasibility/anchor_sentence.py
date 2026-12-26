"""Second stage of the stress test: the matched amounts and the question metric must be in the same sentence.
A change alone needs at least two significant digits. Uses the engine's own closed metric lexicon (plus 'inventories')."""
import json, re
import anchor as A, common as C
from s3_metric_alignment import metrics_named
NAMES = {"Q_REV_001": "revenue", "Q_OPI_001": "operating_income", "Q_NET_001": "net_income", "Q_OCF_001": "operating_cash_flow", "Q_INT_001": "interest_expense"}
SPLIT = re.compile(r"(?<=[.!?;])\s+(?=[A-Z(\u201c])")


def digits(text, v):
    for m in A.AMOUNT.finditer(text):
        n = m[1].replace(",", ""); e = A.UNIT.get((m[2] or "million").lower()); dec = len(n.split(".")[1]) if "." in n else 0
        if abs(abs(v) - float(n) * 10 ** e) <= 0.5 * 10 ** (e - dec) * 1.0001: return len(n.replace(".", "").lstrip("0"))
    return 0


def sentence_anchor(text, q, tab):
    from anchor_inject import strong
    for s in SPLIT.split(text):
        if (NAMES.get(q) not in metrics_named(s)) if q in NAMES else not re.search(r"\binventor(?:y|ies)\b", s, re.I): continue
        if re.search(r"\bsales\b", s) and q == "Q_REV_001": pass
        for (c, _), row in tab.items():
            if c in A.METRIC[q]:
                k = strong(s, row)
                if k and (k != "change" or digits(s, row["change"]) >= 2): return {"concept": c, "kind": k, "sentence": s}
    return None


def tables(path):
    f = A.facts(path.read_text(encoding="utf-8-sig")); cur, pri = A.periods(f); return A.table(f, cur, pri)


if __name__ == "__main__":
    tab = {t: tables(C.EXP / C.FILES[t]) for t in {x["t"] for x in json.load(open(A.HERE / "anchor-inject.json", encoding="utf-8"))}}
    keep = []
    for x in json.load(open(A.HERE / "anchor-inject.json", encoding="utf-8")):
        a = sentence_anchor(x["text"], x["q"], tab[x["t"]])
        if a: keep.append({**x, "anchor": a})
    json.dump(keep, open(A.HERE / "anchor-sentence.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    c = [x for x in keep if x["cause"]]; print("sentence-anchored", len(keep), "causal", len(c), "causal refused by S0", sum(not x["s0"][0] for x in c), "companies", len({x["t"] for x in c}))
    D = json.load(open(A.HERE / "dossiers.json", encoding="utf-8")); cache = {}
    for d in D:
        run = (C.EXP / d["records"][0]).parent; f = run / (d["ticker"] + ".html"); f = f if f.exists() else C.EXP / C.FILES[d["ticker"]]
        if f not in cache: cache[f] = tables(f)
        d["sentence_anchor"] = sentence_anchor(max(d["quotes"], key=len), d["qid"], cache[f])
        if d["sentence_anchor"]: print("DOSSIER", d["ticker"], d["qid"], d["id"], d["sentence_anchor"]["concept"], d["sentence_anchor"]["kind"])
    json.dump(D, open(A.HERE / "dossiers.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for x in c: print(x["t"], x["q"][2:5], x["id"], "S0" if x["s0"][0] else "--", x["anchor"]["kind"], x["path"][-1:] , "|", x["text"][:330])
