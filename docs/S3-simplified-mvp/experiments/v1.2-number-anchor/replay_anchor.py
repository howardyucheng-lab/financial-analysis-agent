"""Replay of 211 saved question records (development data): the anchor may act only on 'unconfirmed_financial_scope'.
Engine paths, engine rule, every later engine check (metric, accounting basis, prior period, cash-flow direction) unchanged."""
import json, re, sys, collections
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import na_common as C, anchor_rule as R
import replay_settings as RS
MODE = {"A": ("LEVELS",), "B": ("CHANGE",), "AB": ("LEVELS", "CHANGE")}
RS.SETTINGS = {"S0": ((0, 0, 0), False), "S1": ((0, 0, 0), "A"), "S2": ((0, 0, 0), "B"), "S3": ((0, 0, 0), "AB")}
NOW = {}


def anchored_role(filing, qid, allowed, original, source, link, target, defs, **kw):
    """The integration contract. The engine's own refusals for a named conflict are never revisited."""
    role, reason = original(source, link, target, defs, **kw)
    if role or reason != "unconfirmed_financial_scope" or target != "consolidated": return role, reason
    path = [R.S.normalize(x) for x in source.get("section_path", [])]
    if R.S.unmapped_local_scope_decision(path, link["quote"]) is not None: return role, reason
    text = source.get("text") or link["quote"]; res = R.scope(link["quote"], text, qid, filing, source.get("section_path", []))
    if res["status"] not in allowed: return role, reason
    if not R.cause_check(link["quote"], res)[0]: return None, "anchor_scope_only_no_cause"
    return link["support"], "number_anchor_" + res["status"].lower()


def folder(job):
    import candidate as K
    run = Path(job[0]); t = json.loads((run / "settings.json").read_text(encoding="utf-8"))["ticker"]
    filing = R.Filing((run / f"{t}.html").read_text(encoding="utf-8-sig"))
    if not hasattr(K, "_qc"): K._qc = K.G["question_context"]
    def qc(qid, *a, **k): NOW["q"] = qid; return K._qc(qid, *a, **k)
    K.G["question_context"] = qc
    rows = None
    for mode in ("A", "B", "AB"):                                  # replay_settings knows one candidate rule at a time
        key = {"A": "S1", "B": "S2", "AB": "S3"}[mode]
        RS.SETTINGS = {"S0": ((0, 0, 0), False), key: ((0, 0, 0), True)}
        K.candidate_role = lambda s, l, target, defs, *, names, combined, target_year, **kw: anchored_role(filing, NOW["q"], MODE[mode], K.ORIGINAL_ROLE, s, l, target, defs, **kw)
        got = RS.folder(job)
        if rows is None: rows = got
        else: [a.update({k: v for k, v in b.items() if k.startswith(key)}) for a, b in zip(rows, got)]
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: rows = [r for x in ex.map(folder, RS.tasks()) for r in x]
    json.dump(rows, open(C.HERE / "replay.json", "w", encoding="utf-8"), indent=1)
    print(len(rows), "S0 reproduced", sum(r["S0"] == r["saved"] for r in rows))
    for s, m in (("S1", "A"), ("S2", "B"), ("S3", "AB")):
        print(m, "existing authorizations changed", sum(bool(x[1]) and x != y for r in rows for x, y in zip(r["S0"], r[s])))
        d = collections.Counter((r["ticker"], r["qid"], x[0][-5:], str(y[1]), y[2]) for r in rows for x, y in zip(r["S0"], r[s]) if x != y); [print("   ", *k, v) for k, v in sorted(d.items())]
        g = collections.defaultdict(int)
        for r in rows: g[r["source"]] += any(x[1] for x in r[s])
        print("   questions with evidence", dict(g))
