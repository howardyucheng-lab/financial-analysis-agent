"""Luna + Sol end-to-end validation (PLAN.zh-TW.md, FREEZE.json). The engine, parser, prompts, schemas and
authorization rules are unchanged; only the model ID used for the final answer changes per arm.

  python run_e2e.py preflight RTX|DVN|CF   # no LLM call
  python run_e2e.py run         # paid: part 2, then part 1 run 1, then part 1 run 2, under the USD cap

Calls run on a few threads. The budget gate reserves each call's worst case before it starts, so parallel calls
cannot pass the cap together. Finished records are kept, so a rerun continues where the last one stopped.
"""
import copy, hashlib, json, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "poc"))
import run_poc as P  # noqa: E402  (asserts the PoC freeze, loads the frozen engine)
from s3_workflow.routing import needs_final, needs_sol, review_route  # noqa: E402

G, EXP = P.G, P.EXP
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
assert sha(HERE / "PLAN.zh-TW.md") == FREEZE["plan_sha256"], "plan changed after freeze"
assert sha(HERE / "final-cases.json") == FREEZE["final_cases_sha256"], "cases changed after freeze"
assert sha(P.ROOT / "scripts/run_s3_mvp.py") == FREEZE["engine_sha256"], "engine changed after freeze"
for name, digest in FREEZE["review_ledgers_sha256"].items():
    assert sha(HERE.parent / name / "llm-ledger.json") == digest, name + " ledger changed"

CASES = json.loads((HERE / "final-cases.json").read_text(encoding="utf-8"))
QUESTIONS = [tuple(x) for x in FREEZE["part1"]["questions"]]
MODELS, RATES = FREEZE["models"], FREEZE["rates_usd_per_1M"]
CAP = FREEZE["options"]["recommended"]["cap_usd"]
LEDGER, RUNS = HERE / "llm-ledger.json", HERE / "runs"
ARMS = ("luna", "mini")
TASK = threading.local()
COND = threading.Condition()
LED = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {"cap_usd": CAP, "calls": []}
STATE = {"reserved": 0.0, "stop": False}


class BudgetStop(BaseException):
    """Not an Exception, so the engine's evaluation wrapper cannot swallow it."""


def spent():
    return sum(c["cost_usd"] for c in LED["calls"])


def dispatch(engine_model, effort, budget, output, prompt, payload, record):
    """Replaces the engine's invoke: replays the saved review, and sends Sol / final-answer calls."""
    if prompt == G["span"].PROMPT:
        if TASK.review is None:
            raise RuntimeError("the review may not be called")
        record.update({k: copy.deepcopy(v) for k, v in TASK.review.items() if k != "parsed"})
        return copy.deepcopy(TASK.review["parsed"])
    if prompt == G["semantic"].prompt:
        stage, model = "sol", MODELS["sol"]
        assert engine_model == model
    elif prompt == G["FINAL"]:
        stage, model = "final", MODELS[TASK.arm]
    else:
        raise RuntimeError("unexpected LLM stage")
    if TASK.dry is not None:
        return TASK.dry(stage, record)
    rin, rout = RATES[model]
    chars = len(prompt) + len(json.dumps(payload, ensure_ascii=False)) + len(json.dumps(output.model_json_schema()))
    worst = (chars / 3 * rin + budget * rout) / 1e6
    with COND:
        while not STATE["stop"] and spent() + STATE["reserved"] + worst > CAP and STATE["reserved"] > 1e-12:
            COND.wait()
        if STATE["stop"] or spent() + STATE["reserved"] + worst > CAP:
            STATE["stop"] = True
            COND.notify_all()
            raise BudgetStop()
        STATE["reserved"] += worst
    error = None
    try:
        return P.ORIG_INVOKE(model, effort, budget, output, prompt, payload, record)
    except Exception as err:
        error = f"{type(err).__name__}: {str(err)[:200]}"
        # ValueError covers a refused, truncated or invalid structured output; anything else is transport.
        TASK.failure = {"stage": stage, "error": error, "structured": isinstance(err, ValueError) or bool(record.get("usage"))
                        or "LengthFinishReason" in type(err).__name__}
        raise
    finally:
        u, meta = record.get("usage") or {}, record.get("metadata") or {}
        i, o = u.get("input_tokens", 0), u.get("output_tokens", 0)
        with COND:
            STATE["reserved"] -= worst
            LED["calls"].append({"part": TASK.part, "arm": TASK.arm, "rep": TASK.rep, "question": TASK.key, "stage": stage,
                                 "model_requested": model, "model_returned": meta.get("model_name"),
                                 "input_tokens": i, "output_tokens": o, "usage_known": bool(u),
                                 "cost_usd": (i * rin + o * rout) / 1e6 if u else worst,
                                 "seconds": round(record.get("seconds", 0), 2), "error": error})
            LEDGER.write_text(json.dumps(LED, indent=1), encoding="utf-8")
            COND.notify_all()


def set_task(part, arm, rep, key, review=None, dry=None):
    TASK.part, TASK.arm, TASK.rep, TASK.key = part, arm, rep, key
    TASK.review, TASK.dry, TASK.failure = review, dry, None


def save(path, rec):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


def guarded_final(ctx):
    """question_final is not wrapped by the engine: keep its error (for example a bad citation ID) in the record."""
    try:
        G["question_final"](ctx)
    except Exception as err:
        ctx.rec["final_error"] = f"{type(err).__name__}: {str(err)[:250]}"
        p = (ctx.rec.get("final") or {}).get("raw")
        ctx.rec["final_raw_on_error"] = p


# ---------------------------------------------------------------- part 2: same final_input for both models
def final_ctx(case):
    saved = json.loads((EXP / case["record"]).read_text(encoding="utf-8-sig"))["final_input"]
    a = saved["evidence_authorization"]
    rec = {}
    ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=saved["comparison_period"]),
                          question={"question": saved["question"]}, numeric={"items": saved["financial_context"]},
                          evidence=saved["evidence"], registry=saved["question_sufficiency"], r1_ids=a["R1"],
                          status=a["R2"]["state"], causes=a["R2"]["spans"], rec=rec)
    return saved, ctx


def part2(case, arm, rep):
    key = f"{case['ticker']}/{case['question']}"
    target = RUNS / "part2" / f"{arm}-r{rep}" / (key.replace("/", "-") + ".json")
    if target.exists():
        return "done"
    set_task(2, arm, rep, key)
    _, ctx = final_ctx(case)
    guarded_final(ctx)
    if TASK.failure and not TASK.failure["structured"]:
        return "transport error, not saved: " + TASK.failure["error"]
    save(target, {"question": key, "arm": arm, "rep": rep, "final_input_sha256": case["final_input_sha256"],
                  "failure": TASK.failure, **{k: ctx.rec.get(k) for k in ("final", "claims", "open_questions", "final_error")}})
    return "FAILED " + ctx.rec["final_error"] if ctx.rec.get("final_error") else "ok"


# ---------------------------------------------------------------- part 1: saved review -> Sol -> authorization -> final
def review_record(t, q, arm, rep):
    paths = [HERE.parent / d / "runs" / f"{arm}-r{rep}" / f"{t}-{q}.json" for d in ("poc", "review21")]
    found = [p for p in paths if p.exists()]
    assert len(found) == 1, (t, q, arm, rep)
    return json.loads(found[0].read_text(encoding="utf-8"))


def downstream(ctx):
    """run_question from the review on, in the engine's own order."""
    rec = ctx.rec
    if review_route(ctx) == "mini":
        G["question_evaluation"](G["question_mini"], ctx)
        rec["sol_needed"] = bool(needs_sol(ctx))
        if rec["sol_needed"]:
            G["question_evaluation"](G["question_sol"], ctx)
        if not ctx.failed_evaluation:
            G["question_evaluation"](G["question_authorization"], ctx)
    G["question_registry"](ctx)
    G["question_reconciliation"](ctx)
    G["question_registry_finalize"](ctx)
    rec["reached_final"] = bool(needs_final(ctx))
    if rec["reached_final"]:
        guarded_final(ctx)


def part1(ctx, t, q, arm, rep):
    target = RUNS / "part1" / f"{arm}-r{rep}" / f"{t}-{q}.json"
    if target.exists():
        return "done"
    set_task(1, arm, rep, f"{t}/{q}", review=review_record(t, q, arm, rep)["mini"])
    downstream(ctx)
    if TASK.failure and not TASK.failure["structured"]:
        return "transport error, not saved: " + TASK.failure["error"]
    keep = ("candidates", "mini", "routing", "semantic_risk", "sol", "sol_needed", "scope_authorization", "evaluation_error",
            "prior_period_excluded_evidence", "registry", "information_gaps", "reached_final", "final_input", "final",
            "claims", "open_questions", "final_error")
    save(target, {"question": f"{t}/{q}", "arm": arm, "rep": rep, "failure": TASK.failure, **{k: ctx.rec.get(k) for k in keep}})
    return (f"sol={ctx.rec.get('sol_needed')} auth={sum(bool(a['role']) for a in ctx.rec.get('scope_authorization') or [])} "
            f"final={ctx.rec['reached_final']} {ctx.rec.get('evaluation_error') or ctx.rec.get('final_error') or ''}")


def build(t, q):
    saved, rec, ctx = P.build(t, q, P.refuse)
    assert rec["mini_input"] == saved["mini_input"], (t, q)
    return saved, ctx


def fresh(ctx):
    """Independent copy of a built context; the parsed filing and company facts are read-only, so they are shared."""
    memo = {id(ctx.docs): ctx.docs, id(ctx.company): ctx.company}
    return copy.deepcopy(ctx, memo)


# ---------------------------------------------------------------- phases
def preflight(ticker):
    """One ticker per process (part 2 is checked with the first)."""
    report = {"part2": [], "replay_of_saved_F_arm": [], "sol_calls_expected": {}}

    class Stop(Exception):
        pass

    def stop(stage, record):
        raise Stop(stage)

    for case in CASES if ticker == "RTX" else []:
        saved, ctx = final_ctx(case)
        set_task(2, "luna", 0, "preflight", dry=stop)
        G["invoke"] = dispatch
        guarded_final(ctx)
        rebuilt = ctx.rec["final_input"]
        same = json.dumps(rebuilt, ensure_ascii=False) == json.dumps(saved, ensure_ascii=False)
        digest = {hashlib.sha256(json.dumps(rebuilt, **k).encode()).hexdigest() for k in
                  ({}, {"ensure_ascii": False}, {"sort_keys": True}, {"ensure_ascii": False, "sort_keys": True})}
        report["part2"].append({"case": f"{case['ticker']}/{case['question']}", "identical": same,
                                "sha_matches_freeze": case["final_input_sha256"] in digest})
    mine = [x for x in QUESTIONS if x[0] == ticker]
    built = {x: build(*x) for x in mine}
    for t, q in mine:
        saved, ctx = built[t, q][0], fresh(built[t, q][1])

        def replay(stage, record):
            return copy.deepcopy(saved["sol"]["parsed"]) if stage == "sol" else json.loads(saved["final"]["raw"])

        set_task(1, "mini", 0, "preflight", review=saved["mini"], dry=replay)
        G["invoke"] = dispatch
        downstream(ctx)
        norm = lambda x: json.loads(json.dumps(x, default=str))
        same = {k: norm(ctx.rec.get(k)) == saved.get(k) for k in ("scope_authorization", "registry", "final_input", "claims")}
        report["replay_of_saved_F_arm"].append({"question": f"{t}/{q}", **same})
    for arm in ARMS:
        for rep in (1, 2):
            n = 0
            for t, q in mine:
                r = review_record(t, q, arm, rep)
                ctx = fresh(built[t, q][1])
                set_task(1, arm, rep, "preflight", review=r["mini"], dry=stop)
                G["invoke"] = dispatch
                downstream(ctx)
                assert ctx.rec.get("routing") == r["routing"], (arm, rep, t, q)
                assert ctx.rec["sol_needed"] == bool(r["needs_sol_computed_not_called"]), (arm, rep, t, q)
                n += ctx.rec["sol_needed"]
            report["sol_calls_expected"][f"{arm}-r{rep}"] = n
    (HERE / f"preflight-{ticker}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    bad = [x for k in ("part2", "replay_of_saved_F_arm") for x in report[k] if False in x.values()]
    print("part 2 identical", sum(x["identical"] and x["sha_matches_freeze"] for x in report["part2"]), "/", len(report["part2"]))
    print("saved F arm reproduced", len(mine) - sum(False in x.values() for x in report["replay_of_saved_F_arm"]), "/", len(mine))
    print("Sol calls expected", report["sol_calls_expected"])
    if bad:
        print(json.dumps(bad, indent=1))
        raise SystemExit("preflight failed")
    print("preflight passed")


def stage(name, jobs, workers):
    def one(job):
        label, fn, args = job
        if STATE["stop"]:
            return
        try:
            print(name, label, fn(*args), flush=True)
        except BudgetStop:
            print(name, label, "STOPPED by budget gate", flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, jobs))
    print(f"-- {name} finished; spent USD {spent():.4f}", flush=True)


def run():
    P.load_dotenv(P.ROOT / ".env")
    G["invoke"] = dispatch
    for rep in (1, 2, 3):
        stage(f"part2-r{rep}", [(f"{a} {c['ticker']}/{c['question']}", part2, (c, a, rep)) for c in CASES for a in ARMS], 6)
    built = {x: build(*x)[1] for x in QUESTIONS}
    for rep in (1, 2):
        jobs = [(f"{a} {t}/{q}", part1, (fresh(built[t, q]), t, q, a, rep)) for t, q in QUESTIONS for a in ARMS]
        G["invoke"] = dispatch  # build() restores the original invoke
        stage(f"part1-r{rep}", jobs, 4)
    print("STOPPED by budget gate" if STATE["stop"] else "all calls done", "| spent USD", round(spent(), 6))


if __name__ == "__main__":
    preflight(sys.argv[2]) if sys.argv[1] == "preflight" else run()
