"""Luna vs Mini evidence-review PoC (plan v2, FREEZE.json). The engine, parser, prompts and schema are unchanged.

For each frozen question the engine's own stages run R1 -> review setup with the saved Retrieval F candidates, then
question_mini is executed once with the model under test. Sol and the final answer are never called.

  python run_poc.py preflight          # no LLM call: rebuilt review input must equal the saved mini_input
  python run_poc.py compat             # 1 Luna call on RTX Q_OPI_001 (replicate 1)
  python run_poc.py run                # remaining calls, round-robin by replicate, under the USD cap
"""
import hashlib, json, sys, time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
ROOT = HERE.parents[4]
sys.path.insert(0, str(EXP / "v1.2-authorization-replay"))
import replay as R  # noqa: E402  loads the frozen engine
from dotenv import load_dotenv  # noqa: E402

G = R.G
ORIG_INVOKE = G["invoke"]
FREEZE = json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(HERE / "PLAN.zh-TW.md") == FREEZE["plan_sha256"], "plan changed after freeze"
assert sha(HERE / "additional-labels.json") == FREEZE["additional_labels_sha256"], "labels changed after freeze"
assert sha(ROOT / "scripts/run_s3_mvp.py") == FREEZE["engine_sha256"], "engine changed after freeze"
PRIMARY = EXP / "v1.2-e2e-paired/runs/primary"
MODELS = FREEZE["models"]
RATES = {m: r for m, r in FREEZE["rates_usd_per_1M"].items()}
CAP = FREEZE["cap_usd"]
BUDGET = FREEZE["call"]["budget"]
LEDGER = HERE / "llm-ledger.json"
RUNS = HERE / "runs"


def ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"cap_usd": CAP, "calls": []}


def spent(led):
    return sum(c["cost_usd"] for c in led["calls"])


def build(t, q, invoke):
    """Run the engine from R1 to review setup (and question_mini when invoke calls a model)."""
    p = PRIMARY / f"F-forced-{t}" / f"{q}.json"
    run = p.parent
    saved = json.loads(p.read_text(encoding="utf-8"))
    settings = json.loads((run / "settings.json").read_text(encoding="utf-8"))
    if settings["ticker"] in R.HELD_OUT:
        raise SystemExit("held-out company")
    company = json.loads((run / "structured.json").read_text(encoding="utf-8"))
    html = (run / f"{t}.html").read_text(encoding="utf-8-sig")
    docs = G["paragraphs"](html, company["filing"])
    args = SimpleNamespace(**{k: settings.get(k) for k in ("ticker", "current", "prior")},
                           fiscal_metadata=saved["fiscal_metadata"])
    rec = {}

    def retrieval(ctx):
        ctx.candidates = saved["candidates"]
        rec.update(candidates=saved["candidates"])

    G["question_retrieval"], G["invoke"] = retrieval, invoke
    try:
        ctx = G["question_context"](q, R.BANK[q], company, docs, None, None, args, rec)
        G["question_r1"](ctx)
        retrieval(ctx)
        G["question_review_setup"](ctx)
        return saved, rec, ctx
    finally:
        G["invoke"] = ORIG_INVOKE


def refuse(*a, **k):
    raise RuntimeError("preflight: LLM calls are disabled")


def preflight():
    out = []
    for t, q in FREEZE["questions"]:
        saved, rec, _ = build(t, q, refuse)
        same = rec.get("mini_input") == saved["mini_input"]
        out.append({"question": f"{t}/{q}", "mini_input_identical": same,
                    "passages": len(rec["mini_input"]["passages"])})
        print(t, q, "identical" if same else "DIFFERENT", len(rec["mini_input"]["passages"]))
    (HERE / "preflight-report.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    if not all(x["mini_input_identical"] for x in out):
        raise SystemExit("preflight failed")
    print("preflight passed; spent so far", round(spent(ledger()), 6))


def call(t, q, arm, rep, led):
    model = MODELS[arm]
    target = RUNS / f"{arm}-r{rep}" / f"{t}-{q}.json"
    if target.exists():
        return "done"
    saved = json.loads((PRIMARY / f"F-forced-{t}" / f"{q}.json").read_text(encoding="utf-8"))
    rin, rout = RATES[model]
    est_in = saved["mini"]["usage"]["input_tokens"] * 1.2
    worst = (est_in * rin + BUDGET * rout) / 1e6
    if spent(led) + worst > CAP:
        return f"gate: spent {spent(led):.4f} + worst {worst:.4f} > {CAP}"

    def invoke(m, effort, budget, output, prompt, payload, record):
        if prompt != G["span"].PROMPT:
            raise RuntimeError("only question_mini may be called")
        return ORIG_INVOKE(model, effort, budget, output, prompt, payload, record)

    saved, rec, ctx = build(t, q, refuse)
    G["invoke"] = invoke
    try:
        G["question_evaluation"](G["question_mini"], ctx)
    finally:
        G["invoke"] = ORIG_INVOKE
    from s3_workflow.routing import needs_sol
    mini = rec.get("mini") or {}
    u = mini.get("usage") or {}
    i, o = u.get("input_tokens", 0), u.get("output_tokens", 0)
    cost = (i * rin + o * rout) / 1e6 if u else worst
    meta = mini.get("metadata") or {}
    led["calls"].append({"arm": arm, "rep": rep, "question": f"{t}/{q}", "model_requested": model,
                         "model_returned": meta.get("model_name"), "system_fingerprint": meta.get("system_fingerprint"),
                         "input_tokens": i, "output_tokens": o, "cost_usd": cost, "usage_known": bool(u),
                         "seconds": round(mini.get("seconds", 0), 2), "error": rec.get("evaluation_error")})
    LEDGER.write_text(json.dumps(led, indent=1), encoding="utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    result = {"question": f"{t}/{q}", "arm": arm, "rep": rep, "model": model,
              "candidate_ids": [c["id"] for c in saved["candidates"]],
              "mini": mini, "routing": rec.get("routing"), "semantic_risk": rec.get("semantic_risk"),
              "evaluation_error": rec.get("evaluation_error"),
              "needs_sol_computed_not_called": None if rec.get("evaluation_error") else needs_sol(ctx)}
    target.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return "error: " + rec["evaluation_error"] if rec.get("evaluation_error") else f"ok ${cost:.5f}"


def main():
    phase = sys.argv[1]
    if phase == "preflight":
        return preflight()
    load_dotenv(ROOT / ".env")
    led = ledger()
    if phase == "compat":
        t, q = FREEZE["showcase"]
        status = call(t, q, "luna", 1, led)
        print("compat", t, q, status, "| spent", round(spent(led), 6))
        if not status.startswith(("ok", "done")):
            raise SystemExit("compatibility check failed; stopping")
        return
    if phase == "run":
        for rep in (1, 2, 3):
            for arm in ("luna", "mini"):
                for t, q in FREEZE["questions"]:
                    status = call(t, q, arm, rep, led)
                    print(f"r{rep} {arm:4s} {t}/{q}: {status}", flush=True)
                    if status.startswith("gate"):
                        print("stopped by budget gate; spent", round(spent(led), 6))
                        return
                    if status.startswith("error") and arm == "luna":
                        print("Luna structured-output failure: regression rule 5; stopping")
                        return
        print("all calls done; spent", round(spent(led), 6))


if __name__ == "__main__":
    main()
