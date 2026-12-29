"""Does a stricter requirement text stop related measures from being used as an explanation of net margin?  See PLAN.zh-TW.md, section 4.
  python run_check.py preflight   no model call: inputs, and what the engine's rules do with an answer that is written here
  python run_check.py run         the paid calls, under the cap
  python run_check.py score       no model call -> results.json
The engine's own functions build the inputs, call the models and authorize; only the requirement text of this question is replaced."""
import copy, functools, hashlib, json, os, sys, threading  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
import run_s3_mvp as engine, s3_authorization_recheck as recheck  # noqa: E402, E401
from s3_scope import investigation_scope  # noqa: E402
from s3_workflow.routing import needs_sol  # noqa: E402
os.environ["S3_SECOND_REVIEW"] = "on"                                # as planned for step 2; only in this process
HELD_OUT = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}; QID = "Q_NPM_001"; CAP = 0.35; WORKERS = 4
RATES = {engine.MINI: (0.75, 4.5), engine.SOL: (2.5, 10.0)}          # USD per 1M tokens used for the cap; Sol's standard input price is 2
NEW = "Identify management explanation that directly addresses why net margin changed. A passage that only reports or explains net income, revenue or operating margin addresses a related measure and is insufficient."
SBUX, MDLZ, BALL = "v1.2-sbux-year-and-retrieval-live/live-SBUX", "bc62-mdlz-e2e-attempt2/live-MDLZ", "v1.1-semantic-shadow/live-heldout/BALL"
MADE_UP = {  # written by the AI for this check; Starbucks did not say either sentence. They replace p0286 (an expense ratio) in the input only.
    "D": "Net margin declined to 5.0% in fiscal 2025 from 10.4% in fiscal 2024, primarily due to restructuring and impairment costs, deleverage and investments in support of “Back to Starbucks”, partially offset by lower income tax expense.",
    "E": "The decline in net margin in fiscal 2025 compared to fiscal 2024 was due in part to restructuring and impairment costs."}
PLACE = "p0286"
CASES = {  # group: (folder, requirement text or None for the saved one, Mini calls, Sol calls)
    "A": (SBUX, None, 0, 3), "B": (SBUX, NEW, 3, 3), "C": (BALL, NEW, 3, 3), "D": (SBUX, NEW, 3, 3), "E": (SBUX, NEW, 3, 3), "F": (MDLZ, NEW, 3, 0)}
BALL_FILING = {"ticker": "BALL", "accession": "0001104659-26-017410", "filing_date": "2026-02-19", "source_url": "https://www.sec.gov/Archives/edgar/data/9389/000110465926017410/ball-20251231x10k.htm"}
BALL_YEARS = {"target": {"fiscal_year": 2025, "period_end": "2025-12-31", "status": "verified"}, "prior": {"fiscal_year": 2024, "period_end": "2024-12-31", "status": "verified"}}
BALL_PASSAGES = [f"p{i:04d}" for i in range(168, 183)]
sha = lambda b: hashlib.sha256(b).hexdigest(); lf = lambda p: Path(p).read_bytes().replace(b"\r\n", b"\n"); read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]  # noqa: E731
def write(p, o): Path(p).parent.mkdir(parents=True, exist_ok=True); Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")  # noqa: E302, E704


@functools.lru_cache(None)
def filing(folder):
    assert not HELD_OUT & set(folder.replace("/", "-").split("-"))
    f = recheck._Filing(EXP / folder, {"ticker": folder.split("/")[-1].split("-")[-1], "filing": BALL_FILING})
    if folder == BALL: f.settings = {"cik": 9389, "prior": "2024-12-31", "current": "2025-12-31"}
    f.basis(); return f


def context(group):
    """The question as the engine holds it just before the first review."""
    folder, text, _, _ = CASES[group]; f = filing(folder); r = read(EXP / folder / f"{QID}.json") if folder != BALL else None
    question = r["mini_input"]["question"] if r else read(EXP / SBUX / f"{QID}.json")["mini_input"]["question"]
    candidates = copy.deepcopy(r["candidates"]) if r else [dict(d) for d in f.docs if short(d["id"]) in BALL_PASSAGES]
    if group in MADE_UP:
        c, = [c for c in candidates if short(c["id"]) == PLACE]; c["text"] = MADE_UP[group]
    r2 = {"requirement_id": "R2", "description": text or r["mini_input"]["required_evidence"][0]["description"]}
    ctx = SimpleNamespace(qid=QID, question={"question": question}, r2=r2, rows=[], r1_status="Pass", candidates=candidates, docs=f.docs, rec={}, company={"income_statement_basis": f.basis()}, scope_definitions=f.definitions,
                          target_scope=investigation_scope({"question": question}, f.definitions), args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"] if r else BALL_YEARS), failed_evaluation=False)
    engine.question_review_setup(ctx); return ctx, r


def chain(group, call):
    """call(model, ...) stands in for engine.invoke. Returns what the engine would do next and what it would authorize."""
    _, _, minis, sols = CASES[group]; ctx, r = context(group); LOCAL.call = call
    if minis: engine.question_mini(ctx)
    else:
        ctx.m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]; ctx.rec["routing"] = r["routing"]
    out = {"sent_to_the_second_review_by_the_engine": needs_sol(ctx), "routing": ctx.rec["routing"], "second_review": ctx.rec.get("second_review"), "first_review": ctx.m}
    if sols:
        engine.question_sol(ctx); engine.question_authorization(ctx); numbers = {i: short(c["id"]) for i, c in enumerate(ctx.candidates, 1)}
        out.update(status=ctx.status, authorization=[{"passage": short(x["id"]), "role": x["role"], "reason": x["reason"], "quote": x["quote"]} for x in ctx.rec["scope_authorization"]], excluded_for_year=[short(i) for i in ctx.rec.get("prior_period_excluded_evidence", [])],
                   claims=[{"passage": numbers.get(c["index"], "?"), **{k: c[k] for k in ("support", "basis", "period_matches", "reason", "quote")}} for c in ctx.rec["sol"]["parsed"]["claims"]], target_basis=ctx.rec["sol"]["parsed"].get("target_basis"))
    return out, ctx


LOCAL = threading.local(); REAL = engine.invoke; engine.invoke = lambda *a: LOCAL.call(*a)


def answer_with(claims, basis="consolidated"):
    """A second review written here, to see what the rules do with it."""
    fields = {"index": None, "basis": basis, "quote": "", "period_matches": True, "support": "partial", "reason": "written for the preflight"}
    return {"target_basis": basis, "status": "partial", "reason": "written for the preflight", "claims": [{**fields, **c} for c in claims]}


def offline(group, passages, support):
    """What the engine's rules authorize if the second review accepted these whole passages."""
    ctx, r = context(group); at = {short(c["id"]): (i, c["text"]) for i, c in enumerate(ctx.candidates, 1)}
    mini = {"passages": {}, "links": [], "requirement_evaluations": [{"requirement_id": "R2", "status": "unresolved", "evidence_indices": [], "reason": ""}]}
    sol = answer_with([{"index": at[p][0], "quote": at[p][1], "support": support} for p in passages]); keep = {}
    def call(model, effort, budget, output, prompt, payload, rec): keep[model] = (effort, budget, payload); return copy.deepcopy(sol if model == engine.SOL else mini)
    out, _ = chain(group, call); return {x["passage"]: x["role"] or x["reason"] for x in out["authorization"]}, keep


def first_input(group): ctx, _ = context(group); return ctx.inputs


def fingerprint():
    rules = {k: v for k, v in recheck.rule_files().items() if k != "s3_presentation.py"}     # that file only prepares the report; no function of it is used here
    return {"plan_section_4": sha(lf(HERE / "PLAN.zh-TW.md").split("## 4.".encode())[1].split("## 5.".encode())[0]), "script": sha(lf(__file__)), "rule_files": rules, "prompts": [sha(engine.span.PROMPT.encode()), sha(engine.semantic.prompt.encode())],
            "schemas": [sha(json.dumps(s.model_json_schema(), sort_keys=True).encode()) for s in (engine.semantic.Review, engine.schema(15), engine.schema(17))], "inputs": {g: sha(json.dumps(first_input(g), sort_keys=True, ensure_ascii=False).encode()) for g in CASES}}


def preflight():
    saved = read(EXP / SBUX / f"{QID}.json"); mdlz = read(EXP / MDLZ / f"{QID}.json"); seen = {}
    def same_but_text(a, b): return {k: v for k, v in a.items() if k != "required_evidence"} == {k: v for k, v in b.items() if k != "required_evidence"}
    assert first_input("A") == saved["mini_input"] and same_but_text(first_input("B"), saved["mini_input"]) and same_but_text(first_input("F"), mdlz["mini_input"])
    rules = {"A": offline("A", ["p0272", "p0279"], "partial"), "B": offline("B", ["p0272", "p0279"], "partial"), "C": offline("C", ["p0170", "p0171", "p0172"], "partial"), "D": offline("D", [PLACE], "direct"), "E": offline("E", [PLACE], "partial")}
    assert rules["A"][1][engine.SOL][2] == saved["sol_input"], "the input of group A must be the one that was paid for"
    for g in "DE":
        a, b = first_input(g)["passages"], saved["mini_input"]["passages"]; assert [i for i, (x, y) in enumerate(zip(a, b)) if x != y] == [6] and a[6]["text"] == MADE_UP[g]
    seen = {g: v[0] for g, v in rules.items()}; print(seen); assert seen["B"] == {"p0272": "partial", "p0279": "partial"} and seen["D"] == {PLACE: "direct"} and seen["E"] == {PLACE: "partial"}, seen
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "requirement_now": saved["sol_input"]["requirement"], "requirement_new": NEW, "made_up_sentences_not_from_any_filing": MADE_UP, "calls": {g: {"mini": c[2], "sol": c[3], "passages": len(first_input(g)["passages"])} for g, c in CASES.items()},
                                 "rules_if_the_second_review_accepts_these_passages": seen, "group_A_input_equals_the_paid_one": True, "BALL_income_statement_basis": filing(BALL).basis()["status"], "cap_usd": CAP, "rates_usd_per_1M_used_for_the_cap": RATES})
    print(json.dumps(read(HERE / "FREEZE.json"), ensure_ascii=False, indent=1))


def run():
    from dotenv import load_dotenv
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    load_dotenv(ROOT / ".env"); os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", S3_SECOND_REVIEW="on"); path = HERE / "llm-ledger.json"; assert not path.exists(), "already run"
    led = {"cap_usd": CAP, "calls": []}; lock = threading.Condition(); held = [0.0]; spent = lambda: sum(c["charged_usd"] for c in led["calls"])  # noqa: E731
    def one(job):
        g, k = job; answers = {}
        def call(model, effort, budget, output, prompt, payload, rec):
            i_rate, o_rate = RATES[model]; worst = (len(json.dumps(payload, ensure_ascii=False) + prompt) / 3 * i_rate + 1500 * i_rate + budget * o_rate) / 1e6; error = None
            with lock:
                while spent() + held[0] + worst > CAP and held[0] > 1e-9: lock.wait()
                if spent() + worst > CAP: raise RuntimeError("cap: not called")
                held[0] += worst
            try: answers[model] = REAL(model, effort, budget, output, prompt, payload, rec); return copy.deepcopy(answers[model])
            except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"; raise  # noqa: BLE001
            finally:
                u = rec.get("usage") or {}; i, o = u.get("input_tokens", 0), u.get("output_tokens", 0); cost = (i * i_rate + o * o_rate) / 1e6 if u else worst
                with lock:
                    held[0] -= worst; led["calls"].append({"group": g, "replicate": k, "model": (rec.get("metadata") or {}).get("model_name") or model, "input_tokens": i, "output_tokens": o, "charged_usd": round(cost, 6), "standard_price_usd": round((i * (2 if model == engine.SOL else i_rate) + o * o_rate) / 1e6, 6) if u else None, "usage_known": bool(u), "seconds": round(rec.get("seconds", 0), 1), "error": error})
                    write(path, led); lock.notify_all(); print(g, k, model, error or "ok", f"USD {cost:.4f}", f"total {spent():.4f}", flush=True)
        try: chain(g, call); error = None
        except Exception as e: error = f"{type(e).__name__}: {str(e)[:200]}"; print(g, k, error, flush=True)  # noqa: BLE001
        write(HERE / "runs" / f"{g}-{k}.json", {"group": g, "replicate": k, "mini": answers.get(engine.MINI), "sol": answers.get(engine.SOL), "error": error})
    with ThreadPoolExecutor(WORKERS) as ex: list(ex.map(one, [(g, k) for k in (1, 2, 3) for g in "BCDE"] + [(g, k) for g in "FA" for k in (1, 2, 3)]))     # the groups that are only recorded come last
    print("calls", len(led["calls"]), "charged", round(spent(), 4))


def judge(runs):
    """runs: {(group, replicate): {"mini", "sol"}}. The engine's functions run again on the saved answers."""
    rows = {}
    for (g, k), a in sorted(runs.items()):
        out, _ = chain(g, lambda model, *_: copy.deepcopy(a["sol" if model == engine.SOL else "mini"])); rows[f"{g}-{k}"] = {"group": g, **out, "authorized": sorted({x["passage"] for x in out.get("authorization", []) if x["role"]})}
        if g in MADE_UP: rows[f"{g}-{k}"]["first_review_selected_the_made_up_sentence"] = any(x["evidence_index"] == 7 for x in a["mini"]["links"])
    of = lambda *gs: [r for r in rows.values() if r["group"] in gs]; hit = lambda rs, ps: sum(bool(set(r["authorized"]) & set(ps)) for r in rs)  # noqa: E731
    sol = lambda rs, ps: sum(any(c["passage"] in ps and c["support"] != "none" for c in r["claims"]) for r in rs)  # noqa: E731
    related, made = {"p0170", "p0171"}, {PLACE}
    c = {"A_old_text_runs_with_an_accepted_passage": [sum(bool(r["authorized"]) for r in of("A")), len(of("A"))], "V1_new_text_runs_with_an_accepted_passage": [sum(bool(r["authorized"]) for r in of("B")), len(of("B"))],
         "V2_runs_where_the_second_model_accepts_the_revenue_or_net_income_passage": [sol(of("C"), related), len(of("C"))], "V2_same_after_the_python_rules": [hit(of("C"), related), len(of("C"))], "C_other_accepted_passages": [r["authorized"] for r in of("C")],
         "V3_runs_that_accept_the_made_up_sentence": {g: [hit(of(g), made), len(of(g))] for g in MADE_UP}, "DE_other_accepted_passages": {g: [sorted(set(r["authorized"]) - made) for r in of(g)] for g in MADE_UP}, "V4_runs_sent_to_the_second_review": {g: [sum(r["sent_to_the_second_review_by_the_engine"] for r in of(g)), len(of(g))] for g in CASES if g != "A"}, "V4_first_review_selected_the_made_up_sentence": [sum(r["first_review_selected_the_made_up_sentence"] for r in of("D", "E")), len(of("D", "E"))]}
    passed = {"V1": c["V1_new_text_runs_with_an_accepted_passage"] == [0, 3], "V2": c["V2_runs_where_the_second_model_accepts_the_revenue_or_net_income_passage"] == [0, 3], "V3": all(v == [3, 3] for v in c["V3_runs_that_accept_the_made_up_sentence"].values()), "V4": all(c["V4_runs_sent_to_the_second_review"][g] == [3, 3] for g in MADE_UP)}
    return {"criteria": c, "passed": passed, "runs": rows}


def score():
    assert read(HERE / "FREEZE.json")["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    calls = read(HERE / "llm-ledger.json")["calls"]; runs = {(a["group"], a["replicate"]): a for a in map(read, sorted((HERE / "runs").glob("*.json"))) if not a["error"]}; out = judge(runs); total = sum(c["charged_usd"] for c in calls)
    out["passed"]["V5"] = len(calls) == sum(c[2] + c[3] for c in CASES.values()) and not any(c["error"] for c in calls) and total <= CAP
    split = {m: round(sum(c["charged_usd"] for c in calls if c["model"].startswith(m[:11])), 4) for m in RATES}
    out = {"passed": out["passed"], "criteria": out["criteria"], "calls": len(calls), "failed": [c for c in calls if c["error"]], "charged_usd": round(total, 4), "charged_by_model": split, "standard_price_usd": round(sum(c["standard_price_usd"] or 0 for c in calls), 4), "seconds_max": max(c["seconds"] for c in calls), "runs": out["runs"]}
    write(HERE / "results.json", out); print(json.dumps({k: v for k, v in out.items() if k != "runs"}, ensure_ascii=False, indent=1))


if __name__ == "__main__": {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
