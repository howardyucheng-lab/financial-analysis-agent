"""Replay with the number anchor (diagnostic), alone and with P1; then the same 34 refused passages under each option,
negative controls, and what Sol already returns. No API call."""
import json, sys, collections, re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import anchor as A, common as C, replay_settings as RS
from anchor_sentence import sentence_anchor, tables, NAMES, SPLIT
from anchor_inject import strong
from s3_metric_alignment import metrics_named
RS.SETTINGS = {"S0": ((0, 0, 0), False), "S1": ((1, 0, 0), False), "S2": ((0, 0, 0), True), "S3": ((1, 0, 0), True)}
CUR = {}


def folder(job):
    import candidate as K
    run = Path(job[0]); t = json.loads((run / "settings.json").read_text(encoding="utf-8"))["ticker"]; tab = tables(run / f"{t}.html")
    real = K.G["question_context"] if not hasattr(K, "_qc") else K._qc
    K._qc = real
    def qc(qid, *a, **k): CUR["q"] = qid; return real(qid, *a, **k)
    K.G["question_context"] = qc
    def role(s, l, target, defs, *, names, combined, target_year, **kw):
        r = K.ORIGINAL_ROLE(s, l, target, defs, **kw)
        if r[0] or r[1] != "unconfirmed_financial_scope" or CUR["q"] not in A.METRIC: return r
        return (l["support"], "number_anchor") if sentence_anchor(l["quote"], CUR["q"], tab) else r
    K.candidate_role = role
    return RS.folder(job)


def controls(t):
    """Sentences that name a metric and whose amounts match a segment fact: does the anchor accept any?"""
    import candidate as K
    html = C.html(t, True); f = A.facts(html); cur, pri = A.periods(f); tab, dim = A.table(f, cur, pri), A.table(f, cur, pri, True); out = []
    seg = {k: r for k, r in dim.items() if any(re.search(r"BusinessSegmentsAxis|Geograph|ProductOrService|LegalEntity", a) for a, _ in k[1])}
    for d in K.G["paragraphs"](html, C.FILING):
        for s in SPLIT.split(d["text"]):
            for q, m in NAMES.items():
                if m not in metrics_named(s): continue
                if any(strong(s, r) in ("change+level", "current+prior") for (c, _), r in seg.items() if c in A.METRIC[q]):
                    out.append([t, d["id"][-5:], q, bool(sentence_anchor(s, q, tab)), s[:260]])
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        a = ex.map(folder, RS.tasks()); b = ex.map(controls, [t for g in C.GROUPS.values() for t in g])
        rows = [r for x in a for r in x]; neg = [r for x in b for r in x]
    json.dump({"replay": rows, "controls": neg}, open(A.HERE / "compare.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(rows), "S0 ok", sum(r["S0"] == r["saved"] for r in rows)); g = collections.defaultdict(list)
    for r in rows: g[r["source"]].append(r)
    for k, rs in g.items(): print(k, len(rs), {n: (sum(bool(x[1]) for r in rs for x in r[s]), sum(any(x[1] for x in r[s]) for r in rs)) for s, n in (("S0", "S0"), ("S1", "P1"), ("S2", "anchor"), ("S3", "P1+anchor"))})
    d = collections.Counter((r["ticker"], r["qid"], x[0][-5:], str(x[1]), str(y[1]), y[2]) for r in rows for x, y in zip(r["S0"], r["S2"]) if x != y); [print("  anchor", *k, v) for k, v in sorted(d.items())]
    print("controls", len(neg), "accepted", sum(x[3] for x in neg)); [print("  ACCEPTED", x) for x in neg if x[3]]; [print("  refused", x[0], x[1], x[4][:150]) for x in neg if not x[3]][:0]
    I = {**json.load(open(A.HERE.parent / "v1.2-parser-investigation/inject.json", encoding="utf-8")), **json.load(open(A.HERE.parent / "v1.2-parser-investigation/inject-sealed.json", encoding="utf-8"))}
    P = json.load(open(A.HERE / "p1-inject.json", encoding="utf-8")); K = [x for x in json.load(open(A.HERE / "anchor-sentence.json", encoding="utf-8")) if x["cause"] and not x["s0"][0]]
    look = lambda J, x, s: bool(J[x["t"]]["changed"].get("X-live-" + x["id"], {s: [None]})[s][0])
    print("34 refused, by option:", {"P1": sum(look(P, x, "S1") for x in K), "P1-P3": sum(look(I, x, "S2") for x in K), "P1-P3+A1": sum(look(I, x, "S3") for x in K)})
    print("  P1-P3+A1 accepts", [(x["t"], x["id"]) for x in K if look(I, x, "S3")])
    for x in K:
        if (x["t"], x["id"]) in {("SBUX", "p0265"), ("SHW", "p0280"), ("RCL", "p0418"), ("TJX", "p0232"), ("MSI", "p0275"), ("WMB", "p0475")}: print(x["t"], x["id"], x["text"][:1500], "\n")
