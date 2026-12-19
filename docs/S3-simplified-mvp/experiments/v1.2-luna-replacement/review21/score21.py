"""Deterministic scoring of the 21-question review comparison against the frozen plan (no LLM, no API call).
Reused PoC runs are read from ../poc/runs for its 8 questions; the 13 new questions from ./runs.

  python score21.py  -> scores21.json (and a printed summary)
"""
import json, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "poc"))
import score as S  # noqa: E402  (reuses roles() and the non-English check only)

FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
ADD = json.loads((HERE / "additional-labels.json").read_text(encoding="utf-8"))
REUSED = {f"{t}/{q}" for t, q in FREEZE["reused_from_poc"]}
KEYS = [f"{t}/{q}" for t, q in FREEZE["questions"]]
RANK = S.RANK
DISPUTED = {k: set(v) for k, v in ADD["disputed_labels"].items() if k != "note"}


def load(arm, rep):
    out = {}
    for key in KEYS:
        t, q = key.split("/")
        base = HERE.parent / "poc" / "runs" if key in REUSED else HERE / "runs"
        p = base / f"{arm}-r{rep}" / f"{t}-{q}.json"
        if p.exists():
            out[key] = json.loads(p.read_text(encoding="utf-8"))
    return out


def sets(key, exclude_disputed=False):
    cons = set(ADD["consolidated_positives"][key])
    if exclude_disputed:
        cons -= DISPUTED.get(key, set())
    seg = set(ADD["segment_only"][key])
    t, q = key.split("/")
    lab = S.LABELS[t][q]
    pos = {S.short(x) for x in lab["Direct"] + lab["Partial"]}
    if exclude_disputed:
        pos -= DISPUTED.get(key, set())
    return {"cons": cons, "seg": seg, "pos": pos, "prior": set(ADD["prior_year_traps"][key]),
            "direct": set(ADD["direct"].get(key, []))}


def score_run(records, keys, exclude_disputed=False):
    m = {k: 0 for k in ("direct_retained", "direct_as_direct", "cons_nominated", "cons_total", "seg_as_direct",
                        "prior_traps", "other_nonpositive", "noanswer_noms", "noanswer_r2_unsupported", "needs_sol",
                        "non_english", "schema_errors", "missing")}
    per = {}
    for key in keys:
        rec = records.get(key)
        if rec is None:
            m["missing"] += 1
            continue
        if rec.get("evaluation_error"):
            m["schema_errors"] += 1
            continue
        s = sets(key, exclude_disputed)
        rl, r2, ids = S.roles(rec)
        nom = {k for k, r in rl.items() if r in RANK}
        m["direct_retained"] += len(s["direct"] & nom)
        m["direct_as_direct"] += sum(1 for d in s["direct"] if rl.get(d) == "direct")
        cin = {p for p in s["cons"] if p in ids}
        m["cons_total"] += len(cin)
        m["cons_nominated"] += len(cin & nom)
        m["seg_as_direct"] += sum(1 for p in s["seg"] if rl.get(p) == "direct")
        prior = len(nom & s["prior"])
        other = len(nom - s["pos"] - s["prior"])
        m["prior_traps"] += prior
        m["other_nonpositive"] += other
        if key in ADD["no_positive_in_top15"]:
            m["noanswer_noms"] += len(nom)
            m["noanswer_r2_unsupported"] += r2 == "unsupported"
        m["needs_sol"] += bool(rec.get("needs_sol_computed_not_called"))
        raw = (rec.get("mini") or {}).get("raw") or ""
        m["non_english"] += bool(S.NON_ENGLISH.search(raw if isinstance(raw, str) else json.dumps(raw)))
        per[key] = {"roles": rl, "r2": r2, "direct": len(s["direct"] & nom), "cons": len(cin & nom),
                    "errors": prior + other + sum(1 for p in s["seg"] if rl.get(p) == "direct")}
    m["errors_total"] = m["prior_traps"] + m["other_nonpositive"] + m["seg_as_direct"]
    m["per_question"] = per
    return m


NUM = ["direct_retained", "direct_as_direct", "cons_nominated", "cons_total", "seg_as_direct", "prior_traps",
       "other_nonpositive", "errors_total", "noanswer_noms", "noanswer_r2_unsupported", "needs_sol", "non_english",
       "schema_errors", "missing"]


def summary(runs):
    return {k: {"mean": statistics.mean(r[k] for r in runs), "range": max(r[k] for r in runs) - min(r[k] for r in runs),
                "runs": [r[k] for r in runs]} for k in NUM}


def maj(runs, key, pred):
    return sum(1 for r in runs if key in r["per_question"] and pred(r["per_question"][key]["roles"]))


def classify(L, M, Ls, Ms):
    reg, imp = [], []
    for key, ds in ADD["direct"].items():
        for d in ds:
            mm, lm = maj(M, key, lambda rl: rl.get(d) in RANK), maj(L, key, lambda rl: rl.get(d) in RANK)
            if mm >= 2 and lm <= 1:
                reg.append(f"Direct loss: {key} {d} (Mini {mm}/3, Luna {lm}/3)")
    for key, segs in ADD["segment_only"].items():
        if key == "rule":
            continue
        for p in segs:
            lm, mm = maj(L, key, lambda rl: rl.get(p) == "direct"), maj(M, key, lambda rl: rl.get(p) == "direct")
            if lm >= 2 and 3 - mm >= 2:
                reg.append(f"Segment-as-direct: {key} {p} (Luna {lm}/3, Mini {mm}/3)")
    if Ls["prior_traps"]["mean"] > Ms["prior_traps"]["mean"] + max(Ms["prior_traps"]["range"], 1):
        reg.append("Prior-year traps increased beyond threshold")
    rr = max(Ls["cons_nominated"]["range"], Ms["cons_nominated"]["range"], 1)
    if Ls["cons_nominated"]["mean"] < Ms["cons_nominated"]["mean"] - rr:
        reg.append("Consolidated recall dropped beyond threshold")
    if Ls["schema_errors"]["mean"] > 0:
        reg.append("Structured-output failure")
    er = max(Ls["errors_total"]["range"], Ms["errors_total"]["range"], 1)
    if Ls["errors_total"]["mean"] < Ms["errors_total"]["mean"] - er:
        imp.append("Traps and errors reduced beyond threshold")
    if Ls["cons_nominated"]["mean"] > Ms["cons_nominated"]["mean"] + rr:
        imp.append("Consolidated recall improved beyond threshold")
    nr = max(Ls["noanswer_noms"]["range"], Ms["noanswer_noms"]["range"], 1)
    if Ls["noanswer_noms"]["mean"] < Ms["noanswer_noms"]["mean"] - nr:
        imp.append("No-answer nominations reduced beyond threshold")
    direct_ok = Ls["direct_retained"]["mean"] >= Ms["direct_retained"]["mean"]
    verdict = "meaningful_regression" if reg else ("clear_improvement" if direct_ok and imp else "inconclusive")
    gap = Ms["cons_nominated"]["mean"] - Ls["cons_nominated"]["mean"]
    return {"verdict": verdict, "regressions": reg, "improvements": imp, "direct_retention_not_lower": direct_ok,
            "thresholds": {"recall_passages": rr, "errors": er, "noanswer": nr},
            "recall_gap_mini_minus_luna": gap,
            "follow_up_rule_7_4": ("recall gap below half the threshold and fewer errors"
                                   if verdict == "inconclusive" and gap < rr / 2
                                   and Ls["errors_total"]["mean"] < Ms["errors_total"]["mean"] else None)}


def tally(L, M, keys):
    out = {"luna_better": [], "luna_worse": [], "same": []}
    for key in keys:
        avg = lambda runs, f: statistics.mean(r["per_question"][key][f] for r in runs if key in r["per_question"])
        lv = (avg(L, "direct"), avg(L, "cons"), -avg(L, "errors"))
        mv = (avg(M, "direct"), avg(M, "cons"), -avg(M, "errors"))
        out["luna_better" if lv > mv else "luna_worse" if lv < mv else "same"].append(key)
    return {k: {"count": len(v), "questions": v} for k, v in out.items()}


def analyse(keys, exclude_disputed=False):
    L = [score_run(load("luna", r), keys, exclude_disputed) for r in (1, 2, 3)]
    M = [score_run(load("mini", r), keys, exclude_disputed) for r in (1, 2, 3)]
    Ls, Ms = summary(L), summary(M)
    return {"luna": Ls, "mini": Ms, "classification": classify(L, M, Ls, Ms), "tally": tally(L, M, keys),
            "_L": L, "_M": M}


def costs():
    out = {}
    for name, path in (("poc_reused", HERE.parent / "poc/llm-ledger.json"), ("review21_new", HERE / "llm-ledger.json")):
        led = json.loads(path.read_text(encoding="utf-8"))
        for arm in ("luna", "mini"):
            c = [x for x in led["calls"] if x["arm"] == arm]
            out[f"{name}_{arm}"] = {"calls": len(c), "usd": sum(x["cost_usd"] for x in c),
                                    "mean_usd": statistics.mean(x["cost_usd"] for x in c),
                                    "median_seconds": statistics.median(x["seconds"] for x in c),
                                    "models_returned": sorted({x["model_returned"] or "?" for x in c})}
    out["review21_new_total_usd"] = sum(v["usd"] for k, v in out.items() if k.startswith("review21_new"))
    return out


def main():
    res = {"primary_21": analyse(KEYS), "sensitivity_excluding_disputed_DVN": analyse(KEYS, True),
           "reused_8": analyse([k for k in KEYS if k in REUSED]), "new_13": analyse([k for k in KEYS if k not in REUSED]),
           "cost": costs()}
    full = res["primary_21"]
    per_question = {k: {"luna": [r["per_question"].get(k) for r in full["_L"]],
                        "mini": [r["per_question"].get(k) for r in full["_M"]]} for k in KEYS}
    for v in res.values():
        if isinstance(v, dict):
            v.pop("_L", None); v.pop("_M", None)
    res["per_question_primary"] = per_question
    (HERE / "scores21.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for name in ("primary_21", "sensitivity_excluding_disputed_DVN", "reused_8", "new_13"):
        r = res[name]
        print(f"\n=== {name}: {r['classification']['verdict']}")
        for k in NUM:
            print(f"  {k:24s} Luna {r['luna'][k]['runs']} mean {r['luna'][k]['mean']:.3g} | Mini {r['mini'][k]['runs']} mean {r['mini'][k]['mean']:.3g}")
        print("  ", json.dumps({x: r["classification"][x] for x in r["classification"] if x != "verdict"}, ensure_ascii=False))
        print("   tally", {k: v["count"] for k, v in r["tally"].items()})
    print(json.dumps(res["cost"], indent=1))


if __name__ == "__main__":
    main()
