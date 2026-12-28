"""Scores the 24 calls that were made before the cap stopped the run (4 of 28 were not called). run_test.py stays as frozen; the criteria are the same, counted over the calls made.   python score_completed.py -> results.json"""
import json
from concurrent.futures import ProcessPoolExecutor
import run_test as T

NOT_CITED = {"said": [], "model_accepts": False, "today": False, "with_names": False}


def score_case(name):
    reps, good, bad = T.CASES[name]; rows = []
    for t in T.TEXTS:
        payload = T.sent(name, t)["payload"]
        for k in range(1, reps + 1):
            p = T.HERE / "runs" / f"{name}-{t}-{k}.json"
            if not p.exists(): continue
            a = T.read(p); got = T.decided(name, a["answer"], payload) if a["answer"] else {}
            rows.append({"case": name, "text": t, "replicate": k, "error": a["error"], "status": (a["answer"] or {}).get("status"), "passages": {x: got.get(x, NOT_CITED) for x in good + bad}, "others_accepted": {x: v for x, v in got.items() if x not in good + bad and (v["model_accepts"] or v["today"] or v["with_names"])}})
    return rows


def main():
    assert T.read(T.HERE / "FREEZE.json")["frozen_before_any_call"] == T.fingerprint(), "changed after the freeze"
    with ProcessPoolExecutor(4) as ex: rows = [r for g in ex.map(score_case, T.CASES) for r in g]
    calls = T.read(T.HERE / "llm-ledger.json")["calls"]; whats = ("model_accepts", "today", "with_names"); out = {}
    for t in T.TEXTS:
        mine = [r for r in rows if r["text"] == t]; n = lambda c, p: {w: f"{sum(r['passages'][p][w] for r in mine if r['case'] == c)}/{sum(r['case'] == c for r in mine)}" for w in whats}
        out[t] = {"must_be_accepted": {f"{c} {p}": n(c, p) for c, (_, good, _) in T.CASES.items() for p in good}, "must_be_refused": {f"{c} {p}": n(c, p) for c, (_, _, bad) in T.CASES.items() for p in bad}, "failed_calls": sum(bool(r["error"]) for r in mine), "others_accepted": sorted({f"{r['case']} {p}" for r in mine for p in r["others_accepted"]}),
                  "target": [{"replicate": r["replicate"], **{k: x[k] for k in ("basis", "support", "reason")}} for r in mine if r["case"] == "SBUX25-operating-income" for x in r["passages"]["p0273"]["said"]], "output_tokens": sum(c["output_tokens"] for c in calls if c["text"] == t) // max(1, sum(c["text"] == t for c in calls))}
    result = {"calls_made": len(calls), "calls_planned": 28, "charged_usd": round(sum(c["charged_usd"] for c in calls), 4), "models": sorted({c["model"] for c in calls}), "summary": out, "answers": rows}
    T.write(T.HERE / "results.json", result); print(json.dumps({k: v for k, v in result.items() if k != "answers"}, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
