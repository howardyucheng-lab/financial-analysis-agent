"""Deterministic scoring of the PoC against the frozen plan v2 (no LLM, no API call).

  python score.py   -> scores.json, showcase-RTX-Q_OPI_001.md (printed summary)
"""
import json, re, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
ADD = json.loads((HERE / "additional-labels.json").read_text(encoding="utf-8"))
LABELS = json.loads((EXP / "v1.2-retrieval-granularity/fresh2/labels.fresh2.frozen.json").read_text(encoding="utf-8"))["labels"]
FACTORS = json.loads((EXP / "v1.2-e2e-paired/factors.frozen.json").read_text(encoding="utf-8"))["factors"]
PRIMARY = EXP / "v1.2-e2e-paired/runs/primary"
RANK = {"direct": 2, "partial": 1}
NON_ENGLISH = re.compile(r"[^\x00-\x7F\u2010-\u2027\u00A0-\u00FF\u2030-\u205E\u20AC]")
short = lambda i: i[-5:]


def sets(key):
    t, q = key.split("/")
    ids = None
    lab = LABELS[t][q]
    pos = {short(x) for x in lab["Direct"] + lab["Partial"]}
    scope = {}
    for f in FACTORS.get(key, []):
        for p in f["paragraphs"]:
            scope.setdefault(p, set()).add(f["scope"])
    seg_only = set(ADD["segment_classification"]["segment_only"].get(key, []))
    cons = {p for p in pos if "consolidated" in scope.get(p, set())} - seg_only
    return {"pos": pos, "direct": {short(x) for x in lab["Direct"]}, "cons": cons, "seg_only": seg_only,
            "prior": set(ADD["prior_year_traps"][key])}


def roles(record):
    parsed = (record.get("mini") or {}).get("parsed") or {}
    ids = [short(i) for i in record["candidate_ids"]]
    out = {}
    for link in parsed.get("links", []):
        if link.get("requirement_id") != "R2":
            continue
        k = ids[link["evidence_index"] - 1]
        r = link.get("role")
        if RANK.get(r, 0) > RANK.get(out.get(k), 0) or k not in out:
            out[k] = r if RANK.get(r, 0) >= RANK.get(out.get(k), 0) else out[k]
    r2 = [r["status"] for r in parsed.get("requirement_evaluations", []) if r.get("requirement_id") == "R2"]
    return out, (r2[0] if r2 else None), ids


def score_run(records):
    """records: {question_key: run record}. Returns per-run metrics."""
    m = {"direct_retained": 0, "direct_as_direct": 0, "cons_nominated": 0, "cons_total": 0, "seg_as_direct": 0,
         "seg_partial_or_context": 0, "prior_traps": 0, "other_nonpositive": 0, "recovered": [], "noanswer_noms": None,
         "noanswer_r2": None, "needs_sol": 0, "non_english": 0, "schema_errors": 0, "per_question": {}}
    for key, rec in records.items():
        s = sets(key)
        if rec.get("evaluation_error"):
            m["schema_errors"] += 1
            continue
        rl, r2, ids = roles(rec)
        nom = {k for k, r in rl.items() if r in RANK}
        d = FREEZE["direct_set"].get(key)
        if d:
            m["direct_retained"] += d in nom
            m["direct_as_direct"] += rl.get(d) == "direct"
        cons_in = {p for p in s["cons"] if p in ids}
        m["cons_total"] += len(cons_in)
        m["cons_nominated"] += len(cons_in & nom)
        m["seg_as_direct"] += sum(1 for p in s["seg_only"] if rl.get(p) == "direct")
        m["seg_partial_or_context"] += sum(1 for p in s["seg_only"] if rl.get(p) in ("partial", "context"))
        m["prior_traps"] += len(nom & s["prior"])
        m["other_nonpositive"] += len(nom - s["pos"] - s["prior"])
        kind = FREEZE["failure_cases"].get(key)
        if kind == "nomination" and nom & s["pos"]:
            m["recovered"].append(key)
        if kind == "R2_evaluation" and r2 in ("partial", "supported") and nom & s["cons"]:
            m["recovered"].append(key)
        if key == "CF/Q_OPM_001":
            m["noanswer_noms"], m["noanswer_r2"] = len(nom), r2
        if rec.get("needs_sol_computed_not_called") or (rec.get("routing") or {}).get("T2") or (rec.get("routing") or {}).get("T3") or rec.get("semantic_risk"):
            m["needs_sol"] += 1
        raw = (rec.get("mini") or {}).get("raw") or ""
        if NON_ENGLISH.search(raw if isinstance(raw, str) else json.dumps(raw)):
            m["non_english"] += 1
        m["per_question"][key] = {"roles": rl, "r2": r2}
    m["cons_recall"] = m["cons_nominated"] / m["cons_total"] if m["cons_total"] else None
    return m


def load(arm, rep):
    out = {}
    for t, q in FREEZE["questions"]:
        p = HERE / "runs" / f"{arm}-r{rep}" / f"{t}-{q}.json"
        if p.exists():
            out[f"{t}/{q}"] = json.loads(p.read_text(encoding="utf-8"))
    return out


def saved_reference():
    out = {}
    for t, q in FREEZE["questions"]:
        d = json.loads((PRIMARY / f"F-forced-{t}" / f"{q}.json").read_text(encoding="utf-8"))
        out[f"{t}/{q}"] = {"candidate_ids": [c["id"] for c in d["candidates"]], "mini": d["mini"],
                           "routing": d.get("routing"), "semantic_risk": d.get("semantic_risk")}
    return out


NUM = ["direct_retained", "direct_as_direct", "cons_recall", "cons_nominated", "seg_as_direct", "seg_partial_or_context",
       "prior_traps", "other_nonpositive", "noanswer_noms", "needs_sol", "non_english", "schema_errors"]


def summary(runs):
    s = {}
    for k in NUM:
        v = [r[k] for r in runs]
        s[k] = {"mean": statistics.mean(v), "range": max(v) - min(v), "runs": v}
    s["recovered_count"] = {"runs": [len(r["recovered"]) for r in runs]}
    return s


def majority(runs, key, pred):
    return sum(1 for r in runs if pred(r["per_question"].get(key, {}).get("roles", {}), r["per_question"].get(key, {}).get("r2")))


def classify(L, M, Ls, Ms):
    reg, imp = [], []
    # 7.1.1 Direct loss
    for key, d in FREEZE["direct_set"].items():
        mm = majority(M, key, lambda rl, r2: rl.get(d) in RANK)
        lm = majority(L, key, lambda rl, r2: rl.get(d) in RANK)
        if mm >= 2 and lm <= 1:
            reg.append(f"Direct loss: {key} {d} (Mini {mm}/3, Luna {lm}/3)")
    # 7.1.2 segment-as-direct on the same passage
    for key, segs in ADD["segment_classification"]["segment_only"].items():
        for p in segs:
            lm = majority(L, key, lambda rl, r2: rl.get(p) == "direct")
            mm = majority(M, key, lambda rl, r2: rl.get(p) == "direct")
            if lm >= 2 and (3 - mm) >= 2:
                reg.append(f"Segment-as-direct: {key} {p} (Luna {lm}/3, Mini {mm}/3)")
    # 7.1.3 prior-year traps
    if Ls["prior_traps"]["mean"] > Ms["prior_traps"]["mean"] + max(Ms["prior_traps"]["range"], 1):
        reg.append("Prior-year traps increased beyond threshold")
    # 7.1.4 recall drop (in passages: compare nominated counts)
    rng = max(Ls["cons_nominated"]["range"], Ms["cons_nominated"]["range"], 1)
    if Ls["cons_nominated"]["mean"] < Ms["cons_nominated"]["mean"] - rng:
        reg.append("Consolidated recall dropped beyond threshold")
    # 7.1.5 schema
    if Ls["schema_errors"]["mean"] > 0:
        reg.append("Structured-output failure")
    # 7.2 improvements
    mini_fail = [k for k in FREEZE["failure_cases"] if sum(k in r["recovered"] for r in M) <= 1]
    luna_rec = [k for k in mini_fail if sum(k in r["recovered"] for r in L) >= 2]
    if len(luna_rec) >= 2:
        imp.append(f"Recovered failure cases in majority of runs: {luna_rec}")
    if Ls["cons_nominated"]["mean"] > Ms["cons_nominated"]["mean"] + rng:
        imp.append("Consolidated recall improved beyond threshold")
    trap = lambda r: r["prior_traps"] + r["seg_as_direct"] + r["other_nonpositive"]
    lt, mt = [trap(r) for r in L], [trap(r) for r in M]
    trng = max(max(lt) - min(lt), max(mt) - min(mt), 1)
    if statistics.mean(lt) < statistics.mean(mt) - trng:
        imp.append("Traps and safety errors reduced beyond threshold")
    direct_ok = Ls["direct_retained"]["mean"] >= Ms["direct_retained"]["mean"]
    if reg:
        verdict = "meaningful_regression"
    elif direct_ok and imp:
        verdict = "clear_improvement"
    else:
        verdict = "inconclusive"
    return {"verdict": verdict, "regressions": reg, "improvements": imp, "direct_retention_not_lower": direct_ok,
            "mini_fresh_failure_cases": mini_fail, "trap_totals": {"luna": lt, "mini": mt, "threshold": trng},
            "recall_threshold_passages": rng}


def ledger_stats():
    led = json.loads((HERE / "llm-ledger.json").read_text(encoding="utf-8"))
    out = {}
    for arm in ("luna", "mini"):
        c = [x for x in led["calls"] if x["arm"] == arm]
        out[arm] = {"calls": len(c), "cost_usd": sum(x["cost_usd"] for x in c),
                    "mean_cost_usd": statistics.mean(x["cost_usd"] for x in c),
                    "mean_output_tokens": statistics.mean(x["output_tokens"] for x in c),
                    "median_seconds": statistics.median(x["seconds"] for x in c),
                    "models_returned": sorted({x["model_returned"] or "?" for x in c})}
    out["total_usd"] = sum(x["cost_usd"] for x in led["calls"])
    return out


def showcase(L, M, ref):
    key = "RTX/Q_OPI_001"
    s = sets(key)
    ids = [short(i) for i in load("luna", 1)[key]["candidate_ids"]]
    cls = lambda p: ("Direct (consolidated)" if p in s["direct"] else "Partial, consolidated" if p in s["cons"]
                     else "segment only" if p in s["seg_only"] else "prior year" if p in s["prior"] else "-")
    ab = {"direct": "D", "partial": "P", "context": "c", None: "·"}
    rows = ["| Passage | Label / class | Mini r1 r2 r3 | Luna r1 r2 r3 | Saved Mini |", "|---|---|---|---|---|"]
    for p in ids:
        mr = " ".join(ab.get(r["per_question"][key]["roles"].get(p), "?") for r in M)
        lr = " ".join(ab.get(r["per_question"][key]["roles"].get(p), "?") for r in L)
        rr = ab.get(ref["per_question"][key]["roles"].get(p), "?")
        rows.append(f"| {p} | {cls(p)} | {mr} | {lr} | {rr} |")
    r2 = lambda runs: " ".join(r["per_question"][key]["r2"] or "?" for r in runs)
    rows.append(f"\nR2 status — Mini: {r2(M)}; Luna: {r2(L)}; saved Mini: {ref['per_question'][key]['r2']}")
    rows.append("\nD = direct, P = partial, c = context, · = not linked to R2.")
    return "\n".join(rows)


def main():
    L = [score_run(load("luna", r)) for r in (1, 2, 3)]
    M = [score_run(load("mini", r)) for r in (1, 2, 3)]
    ref = score_run(saved_reference())
    Ls, Ms = summary(L), summary(M)
    cl = classify(L, M, Ls, Ms)
    out = {"luna": Ls, "mini": Ms, "saved_mini_reference": {k: ref[k] for k in NUM + ["recovered"]},
           "luna_runs": L, "mini_runs": M, "classification": cl, "cost": ledger_stats()}
    (HERE / "scores.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "showcase-RTX-Q_OPI_001.md").write_text("# RTX Q_OPI_001 showcase\n\n" + showcase(L, M, ref) + "\n", encoding="utf-8")
    for k in NUM:
        print(f"{k:24s} Luna {Ls[k]['runs']} mean {Ls[k]['mean']:.3g} | Mini {Ms[k]['runs']} mean {Ms[k]['mean']:.3g} | saved {ref[k]}")
    print("recovered  Luna", [r["recovered"] for r in L])
    print("recovered  Mini", [r["recovered"] for r in M], "| saved", ref["recovered"])
    print(json.dumps(cl, indent=1))
    print(json.dumps(out["cost"], indent=1))


if __name__ == "__main__":
    main()
