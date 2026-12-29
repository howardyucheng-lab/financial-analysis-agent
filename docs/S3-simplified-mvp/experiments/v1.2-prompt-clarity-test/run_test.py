"""Small test: do three clearer sentences in the requirement keep the second model from accepting a reason given for a RATIO as a reason for the AMOUNT, without refusing right evidence?
Development filings only (seen before): a result here can support a wording, it cannot prove it. Engine, system prompt and schema are not changed; only the requirement text differs between the two arms.
  python run_test.py preflight            no model call: inputs, scoring on made-up answers, cost, freeze
  python run_test.py run --cap-usd <cap>  PAID, only after approval
  python run_test.py score                no model call -> results.json"""
import collections, json, os, sys, threading, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; sys.path[:0] = [str(EXP / "v1.2-basis-validation"), str(EXP / "v1.2-scope-review-validation")]
import run_validation as V, run_check as P, measures  # noqa: E402
engine = V.engine; CAP, RATE_IN, RATE_OUT, BUDGET, THREADS = 0.50, 2.5, 10.0, 5200, 3; sha, read, write, short = V.sha, V.read, V.write, V.short
SBUX, MDLZ = "v1.2-sbux-year-and-retrieval-live/live-SBUX", "bc62-mdlz-e2e-attempt2/live-MDLZ"
P.CASES.update({"SBUX25-operating-margin": (SBUX, "Q_OPM_001", {}, []), "MDLZ-operating-income": (MDLZ, "Q_OPI_001", {}, [])})
CASES = {  # name: (answers per arm, passages that must be accepted, passages that must be refused)
    "SBUX25-operating-income": (5, [], ["p0273", "p0296", "p0298", "p0300", "p0302"]),  # p0273 states the amount, but gives its reasons for the margin; the others are segments
    "SBUX25-operating-margin": (3, ["p0273"], ["p0296", "p0298", "p0300", "p0302"]),    # the same passage, asked about the margin
    "MDLZ-operating-income": (3, ["p0351"], ["p0352"]),                                 # p0351: currency items raised operating income (part of the change, opposite direction); p0352: reasons for the margin
    "RTX-operating-income": (3, ["p0305"], [])}                                         # reasons for the amount itself
TEXTS, TARGET = ("today", "clearer"), "SBUX25-operating-income p0273"
CLEARER = ("Partial means that the filing states a reason for part of the change in {0} itself. If a passage reports {0} but gives its reasons for another measure, for example for a ratio when the question asks about an amount, or the reverse, the support is none, not partial. "
           "In basis, name the measure that the stated reason explains, not every figure the passage mentions.")


def sent(name, text):
    r = P.record(name); got = {}; keep = engine.invoke; m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]; today, = [x["description"] for x in r["mini_input"]["required_evidence"] if x["requirement_id"] == "R2"]
    def stop(model, effort, budget, output, prompt, payload, rec): got.update(model=model, effort=effort, budget=budget, output=output, prompt=prompt, payload=payload); raise InterruptedError
    more = CLEARER.format(measures.IN_WORDS[measures.ASKED[P.CASES[name][1]]]); ctx = SimpleNamespace(descriptions=today if text == "today" else f"{today} {more}", inputs=r["mini_input"], m=m, rec={}, args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"])); engine.invoke = stop
    try: engine.question_sol(ctx)
    except InterruptedError: pass
    finally: engine.invoke = keep
    assert (got["model"], got["effort"], got["budget"]) == (engine.SOL, "medium", BUDGET) and "comparison_period" in got["payload"] and "scope" not in got["output"].model_json_schema()["$defs"]["Claim"]["properties"]; return got


def decided(name, answer, payload):
    """{passage: what the model says, and what the rules do with it: as today, and with the comparison of names (step 1 of the other plan)}"""
    f, q, p = P.filing_of(name); p.company, p.basis = p.ticker, f.basis; p.parts = {k: v for k, v in p.segments.items() if set(k.split()) - V.NOT_A_SEGMENT}; r = P.record(name); at = {i: short(c["id"]) for i, c in enumerate(r["candidates"], 1)}; out = collections.defaultdict(lambda: {"said": [], "model_accepts": False, "today": False, "with_names": False})
    for c in answer["claims"]: x = out[at.get(c["index"], "?")]; x["said"].append({k: c[k] for k in ("basis", "support", "period_matches", "reason")}); x["model_accepts"] |= c["support"] in ("direct", "partial")
    for arm in ("today", "with_names"):
        if arm == "with_names": engine.authorization_role = V.with_comparison(p, q["question_id"], [])
        try: got = f.decide(q, {**P.record(name), "sol": {"parsed": answer}, "sol_input": payload})
        finally: engine.authorization_role = V.ORIGINAL
        for i, v in got.items(): out[short(i)][arm] = any(x["role"] for x in v)
    return dict(out)


def score_case(job):
    name, folder = job; reps, good, bad = CASES[name]; rows = []
    for t in TEXTS:
        payload = sent(name, t)["payload"]
        for k in range(1, reps + 1):
            a = read(Path(folder) / f"{name}-{t}-{k}.json"); got = decided(name, a["answer"], payload) if a["answer"] else {}; none = {"said": [], "model_accepts": False, "today": False, "with_names": False}
            rows.append({"case": name, "text": t, "replicate": k, "error": a["error"], "passages": {p: got.get(p, none) for p in good + bad}, "others_accepted": sorted(p for p, x in got.items() if p not in good + bad and x["model_accepts"])})
    return rows


def summary(rows):
    out = {}
    for t in TEXTS:
        mine = [r for r in rows if r["text"] == t]; many = lambda case, p, what: [sum(r["passages"][p][what] for r in mine if r["case"] == case), CASES[case][0]]; whats = ("model_accepts", "today", "with_names")
        out[t] = {"must_be_accepted": {f"{c} {p}": {w: many(c, p, w) for w in whats} for c, (_, good, _) in CASES.items() for p in good}, "must_be_refused": {f"{c} {p}": {w: many(c, p, w) for w in whats} for c, (_, _, bad) in CASES.items() for p in bad}, "failed_calls": sum(bool(r["error"]) for r in mine),
                  "measure_named_for_the_target": [x["basis"] for r in mine if r["case"] == TARGET.split()[0] for x in r["passages"][TARGET.split()[1]]["said"]]}
    old, new = out["today"], out["clearer"]; hit = old["must_be_refused"][TARGET]["model_accepts"][0]; full = lambda d, w: all(x[w][0] == x[w][1] for x in d.values()); zero = lambda d, w: all(x[w][0] == 0 for x in d.values())
    out["criteria"] = {"T0 the error appears with today's text at least 3 of 5 times (otherwise nothing can be compared)": hit >= 3, "T1 new text: the model never accepts the target passage": new["must_be_refused"][TARGET]["model_accepts"][0] == 0, "T2 new text: the model accepts every right passage every time": full(new["must_be_accepted"], "model_accepts"),
                       "T3 new text: after all rules, no wrong passage is authorized": zero(new["must_be_refused"], "with_names"), "T4 new text: whenever the target passage is quoted, a margin is named, so that the program can compare": all(x == "MISMATCH" for x in [measures.compare("Q_OPI_001", b)[0] for b in new["measure_named_for_the_target"]]), "T5 no failed call": not old["failed_calls"] and not new["failed_calls"]}
    return out


def fingerprint(): return {"run_test.py": sha(V.lf(HERE / "run_test.py")), "PLAN.zh-TW.md": sha(V.lf(HERE / "PLAN.zh-TW.md")), "measures.py": sha(V.lf(EXP / "v1.2-basis-validation/measures.py")), "rule_files": V.recheck.rule_files(), "prompt": sha(engine.semantic.prompt.encode())}


def made_up(name, careful):
    _, good, bad = CASES[name]; asked = measures.ASKED[P.CASES[name][1]].replace(" ", "_"); other = "operating_margin" if asked == "operating_income" else "operating_income"
    return {"target_basis": asked, "status": "partial", "reason": "made up", "claims": [{"index": i, "basis": f"consolidated_{asked if short(c['id']) in good or not careful else other}", "quote": c["text"], "period_matches": True, "support": "partial" if short(c["id"]) in good or not careful else "none", "reason": "made up"} for i, c in enumerate(P.record(name)["candidates"], 1) if short(c["id"]) in good + bad]}


def prepare(name): return name, {t: sent(name, t) for t in TEXTS}, {c: made_up(name, c) for c in (True, False)}


def preflight():
    import shutil, tempfile
    tmp = Path(tempfile.mkdtemp())
    with ProcessPoolExecutor(4) as ex:
        ready = {n: (s, a) for n, s, a in ex.map(prepare, CASES)}
        for n, (s, a) in ready.items():
            same = lambda x: {k: v for k, v in x["payload"].items() if k != "requirement"}; assert same(s["today"]) == same(s["clearer"]) and s["today"]["prompt"] == s["clearer"]["prompt"]
            for t in TEXTS: [write(tmp / f"{n}-{t}-{k}.json", {"answer": a[t == "clearer"], "error": None}) for k in range(1, CASES[n][0] + 1)]
        end = summary([x for g in ex.map(score_case, [(n, str(tmp)) for n in CASES]) for x in g])
        flipped = summary([x for g in ex.map(score_case, [(n, str(swap(tmp))) for n in CASES]) for x in g])
    shutil.rmtree(tmp); assert all(end["criteria"].values()), end["criteria"]; v = list(flipped["criteria"].values()); assert not v[0] and not v[1] and not v[4], flipped["criteria"]
    tokens = {t: sum((len(json.dumps(s[t]["payload"], ensure_ascii=False)) + len(s[t]["prompt"])) / V.PER_TOKEN * CASES[n][0] for n, (s, _) in ready.items()) for t in TEXTS}; calls = 2 * sum(c[0] for c in CASES.values()); cost = (sum(tokens.values()) * RATE_IN + calls * V.OUTPUT * RATE_OUT) / 1e6
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "calls": calls, "estimated_usd": round(cost, 3), "cap_usd": CAP, "inputs": {n: {t: sha(json.dumps(s[t]["payload"], sort_keys=True).encode()) for t in TEXTS} for n, (s, _) in ready.items()}, "requirement": {n: {t: s[t]["payload"]["requirement"] for t in TEXTS} for n, (s, _) in ready.items()}})
    print("calls", calls, "estimated USD", round(cost, 3), "cap", CAP, "| made-up right answers pass all criteria, made-up wrong answers fail T0/T1/T4 as they should"); print(ready["SBUX25-operating-income"][0]["clearer"]["payload"]["requirement"])


def swap(tmp):
    """The same made-up answers with the two texts exchanged: the scoring must now fail."""
    other = tmp / "swapped"
    if not other.exists(): other.mkdir(); [(other / p.name.replace("-today-", "-X-").replace("-clearer-", "-today-").replace("-X-", "-clearer-")).write_bytes(p.read_bytes()) for p in tmp.glob("*.json")]
    return other


def run():
    from dotenv import load_dotenv
    frozen = read(HERE / "FREEZE.json"); assert frozen["frozen_before_any_call"] == fingerprint(), "changed after the freeze"; assert sys.argv[2:3] == ["--cap-usd"] and float(sys.argv[3]) == frozen["cap_usd"] == CAP, "the approved cap must be typed in"
    path = HERE / "llm-ledger.json"; assert not path.exists(), "already run"; inputs = {(n, t): sent(n, t) for n in CASES for t in TEXTS}; assert all(sha(json.dumps(s["payload"], sort_keys=True).encode()) == frozen["inputs"][n][t] for (n, t), s in inputs.items())
    load_dotenv(V.ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"); led = {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; stop = []; spent = lambda: sum(c["charged_usd"] for c in led["calls"]); size = lambda s: len(json.dumps(s["payload"], ensure_ascii=False)) / 3.2 + 1200
    def one(job):
        n, t, k = job; s = inputs[n, t]; worst = (size(s) * RATE_IN + BUDGET * RATE_OUT) / 1e6
        with lock:
            while spent() + held[0] + worst > CAP and held[0] > 1e-9: lock.wait()
            if spent() + worst > CAP: stop.append(job); print("cap: not called", job, flush=True); return
            held[0] += worst
        rec, answer, error, start = {}, None, None, time.perf_counter()
        try: answer = engine.invoke(s["model"], s["effort"], s["budget"], s["output"], s["prompt"], s["payload"], rec)
        except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"  # noqa: BLE001
        u = rec.get("usage") or {}; i, o = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = (i * RATE_IN + o * RATE_OUT) / 1e6 if u else worst
        with lock:
            held[0] -= worst; led["calls"].append({"case": n, "text": t, "replicate": k, "model": (rec.get("metadata") or {}).get("model_name") or s["model"], "input_tokens": i, "output_tokens": o, "charged_usd": round(cost, 6), "usage_known": bool(u), "seconds": round(time.perf_counter() - start, 1), "error": error})
            write(path, led); write(HERE / "runs" / f"{n}-{t}-{k}.json", {"case": n, "text": t, "replicate": k, "answer": answer, "error": error, "usage": u}); lock.notify_all(); print(n, t, k, error or answer["status"], f"USD {cost:.4f}", f"total {spent():.4f}", flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, [(n, t, k) for k in range(1, 6) for n in CASES if k <= CASES[n][0] for t in TEXTS]))  # the two texts alternate
    print("calls", len(led["calls"]), "charged", round(spent(), 4), "not called", stop)


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    with ProcessPoolExecutor(4) as ex: rows = [x for g in ex.map(score_case, [(n, str(HERE / "runs")) for n in CASES]) for x in g]
    out = {"summary": summary(rows), "charged_usd": round(sum(c["charged_usd"] for c in read(HERE / "llm-ledger.json")["calls"]), 4), "answers": rows}; write(HERE / "results.json", out); print(json.dumps({k: v for k, v in out.items() if k != "answers"}, ensure_ascii=False, indent=1))


if __name__ == "__main__": {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
