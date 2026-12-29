"""The evaluation population. It is selected WITHOUT the anchor and without any fact value: every engine paragraph with one
sentence that names one of the six metrics (engine lexicon, plus inventories) and says that something changed or gives a cause.
  python population.py dev | validation     -> population-*.json (no anchor result is computed or shown)"""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
import na_common as C
LOWER = 40; CHANGE = re.compile(r"\b(?:increas|decreas|higher|lower|declin|grew|growth|rose|fell|improv|compared (?:to|with)|versus|up|down)\w*\b", re.I)
Q = {"revenue": "Q_REV_001", "operating_income": "Q_OPI_001", "net_income": "Q_NET_001", "operating_cash_flow": "Q_OCF_001", "interest_expense": "Q_INT_001", "inventory": "Q_INV_001"}
def one(a):
    import anchor_rule as R
    t, val = a; G = C.P.engine(); h = C.validation_html(t) if val else C.dev_html(t); out = []
    for d in G["paragraphs"](h, C.P.FILING):
        text = d["text"]
        if len(text) < LOWER: continue
        got = {}
        for s in R.SENTENCE.split(text):
            if not CHANGE.search(s): continue
            quantified = re.search(r"\$\s?\d|\d\s?(?:%|percent)", s); cause = R.CAUSE.search(s)
            if not (quantified and (cause or re.search(r"\b20\d\d\b", s) or R.UP.search(s) or R.DOWN.search(s))): continue
            for _, _, m in R.metric_places(s):
                if m in Q: got.setdefault(m, s)
        for m, s in got.items(): out.append({"t": t, "id": d["id"], "q": Q[m], "path": d["section_path"], "text": text, "sentence": s})
    return out
if __name__ == "__main__":
    val = sys.argv[1] == "validation"
    with ProcessPoolExecutor(6) as ex: rows = [r for x in ex.map(one, [(t, val) for t in (C.VALIDATION if val else C.DEV)]) for r in x]
    json.dump(rows, open(C.HERE / f"population-{sys.argv[1]}.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    import collections; print(len(rows), len({(r["t"], r["id"]) for r in rows}), collections.Counter(r["t"] for r in rows), collections.Counter(r["q"] for r in rows))
