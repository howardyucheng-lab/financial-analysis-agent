"""Does the second model (Sol) recognise which year a passage is about once its input states the target year?  See PLAN.zh-TW.md.
  python run_check.py preflight   no model call: without the new field, the rebuilt input equals the one the engine sent
  python run_check.py run         the paid calls, under the cap
  python run_check.py score       no model call -> results.json"""
import copy, functools, hashlib, importlib.util, json, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
def load(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load("earlier_review", EXP / "v1.2-layer2-second-review/run_review.py"); check = load("period_scan", EXP / "v1.2-period-role-check/scan.py"); engine, recheck, compose_run = old.engine, old.recheck, old.compose_run  # reused: how the engine's own input is rebuilt
sha, lf, read, short, write = old.sha, old.lf, old.read, old.short, old.write
CAP, RATE_IN, RATE_OUT, BUDGET, REPLICATES = 0.35, 2.5, 10.0, 5200, 3; T, P, C = "target year", "prior year", "change only"; RTX = "v1.2-e2e-paired/runs/primary/F-forced-RTX"; SBUX = "v1.2-sbux-second-review-live/live-SBUX"
CASES = {  # name: saved run, question, (index, passage put there, passage it replaces) or None, {passage: my reading before the calls}
    "SBUX-revenue": (SBUX, "Q_REV_001", (4, "p0279", "p0278"), {"p0279": T}),
    "RTX-revenue": (RTX, "Q_REV_001", (15, "p0268", "p0305"), {"p0268": P}),
    "RTX-operating-income": (RTX, "Q_OPI_001", None, {"p0306": P, "p0305": T}),
    "RTX-interest": (RTX, "Q_INT_001", None, {"p0312": P, "p0311": T}),
    "RTX-net-income": (RTX, "Q_NET_001", None, {"p0424": P}),
    "SBUX-cash-flow": (SBUX, "Q_OCF_001", None, {"p0327": T}),
    "MDLZ-revenue": ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_REV_001", None, {"p0338": T, "p0343": C})}
AUTHORIZED_BEFORE = {"p0311", "p0327", "p0338"}                      # p0305 is refused today by a scope rule, which is not part of this check


@functools.lru_cache(None)
def built(name):
    """The saved record; in two cases one candidate is replaced by the passage under test."""
    folder, qid, swap, _ = CASES[name]; assert not any(t in folder.replace("/", "-").split("-") for t in old.HELD_OUT); r = read(EXP / folder / f"{qid}.json")
    if swap:
        i, new, gone = swap; assert short(r["candidates"][i - 1]["id"]) == gone; html = next(x for x in (EXP / folder).glob("*.html") if "prior" not in x.name)
        d, = [x for x in engine.paragraphs(html.read_bytes(), read(EXP / folder / "structured.json")["filing"]) if short(x["id"]) == new]; r["candidates"][i - 1] = d
        r["mini_input"]["passages"][i - 1] = {"index": i, "section": d.get("section", ""), "text": d["text"], "section_path": d.get("section_path", [])}
    return r


def record(name): return copy.deepcopy(built(name))


@functools.lru_cache(None)
def filing(name):
    """The parsed filing and the question, read once per case."""
    folder, qid, _, _ = CASES[name]; report = compose_run(EXP / folder); q, = [x for x in report["questions"] if x["question_id"] == qid]; return q, recheck._Filing(EXP / folder, report)


def sent(name):
    r = record(name); s = old.engine_input(r); s["payload"] = {**s["payload"], "comparison_period": {k: {"fiscal_year": r["fiscal_metadata"][k]["fiscal_year"], "period_end": r["fiscal_metadata"][k]["period_end"]} for k in ("target", "prior")}}; return s


def explicit_conflict(text, fm):
    """The proposed Python rule: the prior and an even earlier year are named, the target year is not."""
    return CURRENT(text, fm) and check.kind(text, fm["prior"]["fiscal_year"], fm["target"]["fiscal_year"]) == "names an even earlier year"


CURRENT = engine.prior_only_disclosure


def decide(name, answer):
    q, f = filing(name); r = {**record(name), "sol": {"parsed": answer}}; engine.prior_only_disclosure = explicit_conflict
    try: got = f.decide(q, r)
    finally: engine.prior_only_disclosure = CURRENT
    return {short(k): next((x for x in v if x["role"]), v[0]) for k, v in got.items()}


def fingerprint(): return {"plan": sha(lf(HERE / "PLAN.zh-TW.md")), "script": sha(lf(__file__)), "reused_scripts": [sha(lf(m.__file__)) for m in (old, check)], "rule_files": recheck.rule_files(), "prompt": sha(engine.semantic.prompt.encode()), "schema": sha(json.dumps(engine.semantic.Review.model_json_schema(), sort_keys=True).encode()), "inputs": {n: sha(json.dumps(sent(n)["payload"], sort_keys=True, ensure_ascii=False).encode()) for n in CASES}}


def preflight():
    same, rows = 0, {}
    for n, (folder, qid, swap, want) in CASES.items():
        r, s = record(n), sent(n); without = {k: v for k, v in s["payload"].items() if k != "comparison_period"}
        if r.get("sol_input") and not swap: assert without == r["sol_input"], n; same += 1
        assert set(want) <= {short(c["id"]) for c in r["candidates"]} and (s["model"], s["effort"], s["budget"]) == (engine.SOL, "medium", BUDGET) and [p["text"] for p in s["payload"]["passages"]] == [p["text"] for p in r["mini_input"]["passages"]]
        rows[n] = {"requirement": s["payload"]["requirement"], "passages_sent": len(s["payload"]["passages"]), "comparison_period": s["payload"]["comparison_period"], "reading": want}
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "inputs_equal_to_the_saved_ones_without_the_new_field": same, "cases": rows, "calls": len(CASES) * REPLICATES, "cap_usd": CAP, "rates_usd_per_1M_used_for_the_cap": [RATE_IN, RATE_OUT]}); print(same, json.dumps(rows, ensure_ascii=False, indent=1))


def run():
    from dotenv import load_dotenv
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    load_dotenv(ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"); path = HERE / "llm-ledger.json"; assert not path.exists(), "already run"
    led = {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; stop = []; inputs = {n: (sent(n), record(n)["mini"]["usage"]["input_tokens"]) for n in CASES}; spent = lambda: sum(c["charged_usd"] for c in led["calls"])
    def one(job):
        n, k = job; s, size = inputs[n]; worst = (size * 1.4 * RATE_IN + BUDGET * RATE_OUT) / 1e6
        with lock:
            while spent() + held[0] + worst > CAP and held[0] > 1e-9: lock.wait()
            if spent() + worst > CAP: stop.append(job); print("cap: not called", job, flush=True); return
            held[0] += worst
        rec, answer, error = {}, None, None
        try: answer = engine.invoke(s["model"], s["effort"], s["budget"], s["output"], s["prompt"], s["payload"], rec)
        except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"  # noqa: BLE001
        u = rec.get("usage") or {}; i, o = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = (i * RATE_IN + o * RATE_OUT) / 1e6 if u else worst
        with lock:
            held[0] -= worst; led["calls"].append({"case": n, "replicate": k, "model": (rec.get("metadata") or {}).get("model_name") or s["model"], "input_tokens": i, "output_tokens": o, "charged_usd": round(cost, 6), "standard_price_usd": round((i * 2 + o * 10) / 1e6, 6) if u else None, "usage_known": bool(u), "seconds": round(rec.get("seconds", 0), 1), "error": error})
            write(path, led); write(HERE / "runs" / f"{n}-{k}.json", {"case": n, "replicate": k, "answer": answer, "error": error, "usage": u}); lock.notify_all(); print(n, k, error or answer["status"], f"USD {cost:.4f}", f"total {spent():.4f}", flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, [(n, k) for k in range(1, REPLICATES + 1) for n in CASES]))
    print("calls", len(led["calls"]), "charged", round(spent(), 4), "not called", stop)


def judge(answers):
    """answers: {(case, replicate): the model's answer}. One row per passage under test, plus every other passage that would be authorized."""
    rows, other = {}, []
    for (n, k), a in sorted(answers.items()):
        cand = {i: short(c["id"]) for i, c in enumerate(record(n)["candidates"], 1)}; want = CASES[n][3]; got = decide(n, a); claims = {}
        for c in a["claims"]: claims.setdefault(cand.get(c["index"], "?"), []).append(c)
        for p, reading in want.items():
            mine = claims.get(p, []); v = got.get(p) or {"role": None, "reason": "not nominated"}
            rows.setdefault(p, {"case": n, "reading": reading, "results": []})["results"].append({"replicate": k, "accepted_by_the_second_model": any(c["period_matches"] and c["support"] != "none" for c in mine), "authorized": v["role"], "engine_reason": v["reason"], "claims": [{x: c[x] for x in ("period_matches", "support", "basis", "reason", "quote")} for c in mine]})
        other += [{"case": n, "replicate": k, "passage": p, "role": v["role"], "quote": v["quote"], "second_model_reason": [c["reason"] for c in claims.get(p, [])]} for p, v in got.items() if p not in want and v["role"]]
    ok = lambda p: sum(r["accepted_by_the_second_model"] for r in rows[p]["results"]); au = lambda p: sum(bool(r["authorized"]) for r in rows[p]["results"]); n = lambda ps: sum(len(rows[p]["results"]) for p in ps); early = ["p0306", "p0312", "p0424"]; now = ["p0305", "p0311", "p0327", "p0338"]
    v = {"V1_p0279_accepted_and_authorized": [ok("p0279"), au("p0279"), n(["p0279"])], "V2_p0268_accepted": [ok("p0268"), n(["p0268"])], "V3_prior_year_accepted": [sum(map(ok, early)), n(early)], "V4_target_year_accepted": [sum(map(ok, now)), n(now)], "V4_still_authorized": [sum(map(au, sorted(AUTHORIZED_BEFORE))), n(AUTHORIZED_BEFORE)], "V4_change_only_authorized": [au("p0343"), n(["p0343"])], "V5_other_authorized": other}
    passed = {"V1": ok("p0279") == au("p0279") == n(["p0279"]), "V2": ok("p0268") == 0, "V3": not sum(map(ok, early)), "V4": sum(map(ok, now)) == n(now) and sum(map(au, AUTHORIZED_BEFORE)) == n(AUTHORIZED_BEFORE) and au("p0343") == 0}
    return {"criteria": v, "passed": passed, "prior_year_authorized_after_python": sum(map(au, [*early, "p0268"])), "passages": rows}


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    runs = [read(f) for f in sorted((HERE / "runs").glob("*.json"))]; calls = read(HERE / "llm-ledger.json")["calls"]; out = judge({(a["case"], a["replicate"]): a["answer"] for a in runs if a["answer"]}); total = sum(c["charged_usd"] for c in calls)
    out["passed"]["V5"] = "read by hand" if out["criteria"]["V5_other_authorized"] else True; out["passed"]["V6"] = len(calls) == len(CASES) * REPLICATES and not any(c["error"] for c in calls) and total <= CAP
    out.update(calls=len(calls), failed=[c for c in calls if c["error"]], charged_usd=round(total, 4), standard_price_usd=round(sum(c["standard_price_usd"] or 0 for c in calls), 4), seconds_mean_max=[round(sum(c["seconds"] for c in calls) / len(calls), 1), max(c["seconds"] for c in calls)]); write(HERE / "results.json", out); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
