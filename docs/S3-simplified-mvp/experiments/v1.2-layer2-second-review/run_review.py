"""Does the second model (Sol) separate a stated reason from a restated change?  See PLAN.zh-TW.md.
  python run_review.py preflight   no model call: the rebuilt input equals what the engine sends
  python run_review.py run         the paid calls, under the cap
  python run_review.py score       no model call: the engine's own authorization on the answers -> results.json"""
import copy, hashlib, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import run_s3_mvp as engine, s3_authorization_recheck as recheck  # noqa: E402
from s3_report_composer import compose_run  # noqa: E402
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}; CAP, RATE_IN, RATE_OUT, BUDGET, REPLICATES = 0.30, 2.5, 10.0, 5200, 3
CASES = {  # name: saved run, question, {passage: my reading before the calls}
    "SBUX-revenue": ("demo-sbux/live-SBUX", "Q_REV_001", {"p0272": "change only"}),
    "MDLZ-revenue-A": ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_REV_001", {"p0338": "reason", "p0343": "change only"}),
    "MDLZ-revenue-B": ("three-company-bc56-e2e/live-MDLZ", "Q_REV_001", {"p0338": "reason", "p0343": "change only"}),
    "UNP-cash-flow": ("final-e2e/live-UNP", "Q_OCF_001", {"p0265": "reason"}),
    "SBUX-cash-flow": ("demo-sbux/live-SBUX", "Q_OCF_001", {"p0327": "reason"}),
    "CF-cash-flow": ("v1.2-e2e-paired/runs/primary/F-forced-CF", "Q_OCF_001", {"p0548": "reason"})}
sha = lambda b: hashlib.sha256(b).hexdigest(); lf = lambda p: Path(p).read_bytes().replace(b"\r\n", b"\n"); read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]
def write(p, o): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
def record(name): folder, qid, _ = CASES[name]; assert not any(t in folder.replace("/", "-").split("-") for t in HELD_OUT); return read(EXP / folder / f"{qid}.json")


def engine_input(r):
    """What question_sol sends for this saved record; the call itself is intercepted."""
    sent = {}; m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]
    def stop(model, effort, budget, output, prompt, payload, rec): sent.update(model=model, effort=effort, budget=budget, output=output, prompt=prompt, payload=payload); raise InterruptedError
    ctx = SimpleNamespace(descriptions=r["mini_input"]["required_evidence"][0]["description"], inputs=r["mini_input"], m=m, rec={}); old = engine.invoke; engine.invoke = stop
    try: engine.question_sol(ctx)
    except InterruptedError: pass
    finally: engine.invoke = old
    return sent


def fingerprint(): return {"plan": sha(lf(HERE / "PLAN.zh-TW.md")), "script": sha(lf(__file__)), "rule_files": recheck.rule_files(), "prompt": sha(engine.semantic.prompt.encode()), "schema": sha(json.dumps(engine.semantic.Review.model_json_schema(), sort_keys=True).encode()), "inputs": {n: sha(json.dumps(engine_input(record(n))["payload"], sort_keys=True, ensure_ascii=False).encode()) for n in CASES}}


def preflight():
    other = [(f, q) for f, q in (("demo-sbux/live-SBUX", "Q_OPI_001"), ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_OPI_001"), ("final-e2e/live-VZ", "Q_NET_001")) if (r := read(EXP / f / f"{q}.json")).get("sol_input")]     # questions the engine did send to Sol: the rebuilt input must be the saved one
    for f, q in other: r = read(EXP / f / f"{q}.json"); assert engine_input(r)["payload"] == r["sol_input"], (f, q)
    rows = {}
    for n, (folder, qid, want) in CASES.items():
        r = record(n); s = engine_input(r); ids = {short(c["id"]) for c in r["candidates"]}; assert not r.get("sol") and set(want) <= ids and (s["model"], s["effort"], s["budget"]) == (engine.SOL, "medium", BUDGET); before = decide(n, None); rows[n] = {"passages_sent": len(s["payload"]["passages"]), "authorized_now_with_the_first_model_only": sorted(k for k, v in before.items() if v["role"])}; assert set(want) <= {k for k, v in before.items() if v["role"]}, (n, before)
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "saved_second_reviews_rebuilt_identically": len(other), "cases": rows, "calls": len(CASES) * REPLICATES, "cap_usd": CAP, "rates_usd_per_1M_used_for_the_cap": [RATE_IN, RATE_OUT]}); print(json.dumps(read(HERE / "FREEZE.json"), indent=1)[:3500])


def decide(name, answer):
    """Current engine: saved first review + this second review -> what is authorized."""
    folder, qid, _ = CASES[name]; r = record(name); report = compose_run(EXP / folder); q, = [x for x in report["questions"] if x["question_id"] == qid]
    r = {**r, "sol": {"parsed": answer} if answer else None}; got = recheck._Filing(EXP / folder, report).decide(q, r); return {short(k): next((x for x in v if x["role"]), v[0]) for k, v in got.items()}


def run():
    from dotenv import load_dotenv
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    load_dotenv(ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false"); path = HERE / "llm-ledger.json"; led = read(path) if path.exists() else {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; stop = []
    sent = {n: engine_input(record(n)) for n in CASES}; spent = lambda: sum(c["charged_usd"] for c in led["calls"]); done = {(c["case"], c["replicate"]) for c in led["calls"]}
    def one(job):
        n, k = job; s = sent[n]
        if job in done: return
        worst = (record(n)["mini"]["usage"]["input_tokens"] * 1.4 * RATE_IN + BUDGET * RATE_OUT) / 1e6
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


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    rows, extra, detail = {}, [], []
    for n, (folder, qid, want) in CASES.items():
        cand = {i: c for i, c in enumerate(record(n)["candidates"], 1)}
        for f in sorted((HERE / "runs").glob(f"{n}-?.json")):
            a = read(f); k = a["replicate"]
            if a["error"]: detail.append({"case": n, "replicate": k, "error": a["error"]}); continue
            got = decide(n, a["answer"]); claims = {}
            for c in a["answer"]["claims"]: claims.setdefault(short(cand[c["index"]]["id"]) if c["index"] in cand else "?", []).append(c)
            for p in want: v = got.get(p) or {"role": None, "reason": "not_cited"}; rows.setdefault(f"{n} {p}", {"reading": want[p], "results": []})["results"].append({"replicate": k, "authorized": v["role"], "engine_reason": v["reason"], "second_model": [[c["support"], c["basis"], c["reason"]] for c in claims.get(p, [])]})
            for p, v in got.items():
                if p not in want and v["role"]: extra.append({"case": n, "replicate": k, "passage": p, "role": v["role"], "engine_reason": v["reason"], "quote": v["quote"], "second_model_reason": [c["reason"] for c in claims.get(p, [])]})
            detail.append({"case": n, "replicate": k, "status": a["answer"]["status"], "claims": {p: [c["support"] for c in v] for p, v in claims.items()}, "authorized": {p: v["role"] for p, v in got.items() if v["role"]}, "rejected": {p: v["reason"] for p, v in got.items() if not v["role"]}})
    yes = lambda x: sum(bool(r["authorized"]) for r in x["results"]); change, reason = ([x for x in rows.values() if x["reading"] == w] for w in ("change only", "reason")); calls = read(HERE / "llm-ledger.json")["calls"]
    out = {"C1_change_only_authorized": [sum(map(yes, change)), sum(len(x["results"]) for x in change)], "C2_reason_authorized": [sum(map(yes, reason)), sum(len(x["results"]) for x in reason)], "C2_groups_with_at_least_2_of_3": [sum(yes(x) >= 2 for x in reason), len(reason)], "C3_groups_not_the_same_every_time": [k for k, x in rows.items() if len({r["authorized"] for r in x["results"]}) > 1], "C4_other_passages_authorized": extra, "C5_failed_calls": [c for c in calls if c["error"]],
           "calls": len(calls), "charged_usd": round(sum(c["charged_usd"] for c in calls), 4), "standard_price_usd": round(sum(c["standard_price_usd"] or 0 for c in calls), 4), "seconds_mean_max": [round(sum(c["seconds"] for c in calls) / len(calls), 1), max(c["seconds"] for c in calls)], "passages": rows, "calls_in_detail": detail}
    write(HERE / "results.json", out); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
