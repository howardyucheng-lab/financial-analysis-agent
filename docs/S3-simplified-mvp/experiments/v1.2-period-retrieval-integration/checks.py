"""The changed engine on saved data. No model call, no download, nothing saved is changed.   python checks.py  ->  checks.json
P  the 21 paid answers of v1.2-period-role-validation/ through the engine itself: same input as paid for, same decisions
R  retrieval F in the engine: the candidates of the paired F runs, and Starbucks (never tested with F before), with saved vectors
A  every saved run: which questions go to the second review, compared with the engine before the change; saved second reviews never saw the years
C  the spending gate: highest amount committed plus reserved in one run, with the second review on, without and with retrieval F"""
import copy, hashlib, importlib.util, json, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]; CACHE = EXP / "v1.2-retrieval-granularity/cache"; PAIR = "v1.2-e2e-paired/runs/primary"
def load(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def paid(_):
    v = load("period_validation", EXP / "v1.2-period-role-validation/run_check.py"); e = v.engine; os.environ[e.SECOND_REVIEW] = "on"; frozen = read(v.HERE / "FREEZE.json")["frozen_before_any_call"]["inputs"]; want = read(v.HERE / "results.json")["passages"]; rows, inputs = [], 0
    for n in v.CASES:
        r = v.record(n); q, f = v.filing(n); m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]
        ctx = SimpleNamespace(descriptions=r["mini_input"]["required_evidence"][0]["description"], inputs=r["mini_input"], m=m, rec={}, args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"])); invoke = e.invoke; e.invoke = lambda *_: {"status": "", "reason": "", "claims": []}
        try: e.question_sol(ctx)
        finally: e.invoke = invoke
        inputs += hashlib.sha256(json.dumps(ctx.rec["sol_input"], sort_keys=True, ensure_ascii=False).encode()).hexdigest() == frozen[n]
        for k in (1, 2, 3):
            got = f.decide(q, {**r, "sol": {"parsed": read(v.HERE / "runs" / f"{n}-{k}.json")["answer"]}, "sol_input": ctx.rec["sol_input"]}); role = {short(i): next((x["role"] for x in s if x["role"]), None) for i, s in got.items()}
            for p in v.CASES[n][3]: old, = [x for x in want[p]["results"] if x["replicate"] == k]; rows.append([n, p, k, role.get(p), role.get(p) == old["authorized"]])
            rows += [[n, "another passage: " + p, k, x, False] for p, x in role.items() if x and p not in v.CASES[n][3]]
    return {"engine_input_equals_the_paid_input": f"{inputs}/{len(v.CASES)}", "decisions": len(rows), "different_from_the_validation": [r for r in rows if not r[4]], "authorized": dict(Counter(f"{r[0]} {r[1]}" for r in rows if r[3]))}


def candidates(folder, ticker, cache, questions, years=None):
    """The engine's own retrieval step for the saved vectors, with the switch off and on."""
    import numpy as np, run_s3_mvp as e
    d = EXP / folder; docs = e.paragraphs((d / f"{ticker}.html").read_text(encoding="utf-8-sig"), read(d / "structured.json")["filing"]); z, q = np.load(CACHE / f"{cache}.npz"), np.load(CACHE / "target-year-queries.npz")
    assert hashlib.sha256("\n\x00".join(x["text"] for x in docs).encode()).hexdigest() == str(z["digest"]), "not the filing of the saved vectors"
    fm, s, bank = read(d / "fiscal-metadata.json"), read(d / "settings.json"), read(e.QUESTION_BANK)["questions"]; old = dict(zip(map(str, z["qids"]), z["queries"])); new = dict(zip(map(str, q["texts"]), q["vectors"])); out = {}
    for qid in questions:
        out[qid] = {}
        for value in ("off", "on"):
            if value == "off" and qid not in old: continue
            asked = []; os.environ[e.RETRIEVAL_F] = value; e.embed = lambda c, texts, r: asked.extend(texts) or np.asarray([new[texts[0]] if value == "on" else old[qid]], dtype=np.float32)  # noqa: B023
            ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=fm, **{k: s[k] for k in ("current", "prior")}), question=bank[qid], docs=docs, vectors=z["docs"], client=None, rows=[], rec={}, qid=qid, r2={"description": "x"}, r1_status="Pass"); e.question_retrieval(ctx); e.question_review_setup(ctx)
            out[qid][value] = {"query": asked[0], "ids": [c["id"] for c in ctx.candidates], "headings_left_out": (ctx.rec.get("retrieval_f") or {}).get("headings_left_out"), "bytes": len(json.dumps(ctx.inputs, ensure_ascii=False).encode())}
    os.environ.pop(e.RETRIEVAL_F); return out


FACTORS = (1, 1.15, 1.35)      # input size with retrieval F: the mean of the earlier confirmation (+14.9%) and a little above Starbucks (+32%)
FILINGS = [(f"{PAIR}/F-forced-RTX", "RTX", "RTX"), (f"{PAIR}/F-forced-DVN", "DVN", "DVN"), (f"{PAIR}/F-forced-CF", "CF", "CF"), ("v1.2-sbux-second-review-live/live-SBUX", "SBUX", "SBUX"), ("bc62-mdlz-e2e-attempt2/live-MDLZ", "MDLZ", "MDLZ")]


def retrieval(i):
    folder, ticker, cache = FILINGS[i]; import numpy as np
    qs = [q for q in ("Q_REV_001", "Q_OPM_001", "Q_OPI_001", "Q_OCF_001", "Q_INT_001", "Q_NET_001", "Q_INV_001") if (EXP / folder / f"{q}.json").exists()]; got = candidates(folder, ticker, cache, qs); saved = {q: [c["id"] for c in read(EXP / folder / f"{q}.json")["candidates"]] for q in qs}; paired = folder.startswith(PAIR)
    row = {"questions": len(qs), "same_as_the_saved_run": sum(got[q]["on" if paired else "off"]["ids"] == saved[q] for q in qs if ("on" if paired else "off") in got[q]), "compared": sum(("on" if paired else "off") in got[q] for q in qs), "compared_with": "the paired F run" if paired else "the saved run, switch off",
           "headings_left_out": sum(len(got[q]["on"]["headings_left_out"]) for q in qs), "input_size_on_over_off": {q: round(got[q]["on"]["bytes"] / got[q]["off"]["bytes"], 3) for q in qs if "off" in got[q]}}
    if ticker == "SBUX": row["questions_in_detail"] = {q: {v: [short(x) for x in y["ids"]] for v, y in got[q].items()} | {"headings_left_out": [short(x) for x in got[q]["on"]["headings_left_out"]]} for q in qs}
    return ticker, row


def one(folder):
    import httpx, run_s3_mvp as engine, s3_acceptance_budget as gate, s3_authorization_recheck as again; from s3_report_composer import compose_run
    d = EXP / folder; report = compose_run(d); records = {p.stem: read(p) for p in sorted(d.glob("Q_*.json"))}; filing = again._Filing(d, report); rows = []; ask = engine.awaiting_second_review; new_rule = engine.excluded_for_year; seen = []; os.environ[engine.SECOND_REVIEW] = "on"
    def spy(ctx): seen.append(ask(ctx)); return seen[-1]
    before = lambda link, ctx: engine.prior_only_disclosure(link["quote"], ctx.args.fiscal_metadata)      # the rule of 4b4bd462
    for q in report["questions"]:
        r = records.get(q["question_id"]) or {}
        if not (r.get("mini") or {}).get("parsed"): continue
        row = {"run": folder, "question": q["question_id"], "second_review_saved": bool(r.get("sol"))}
        try:
            engine.awaiting_second_review = spy
            for name, rule in (("before", before), ("after", new_rule)):
                engine.excluded_for_year = rule; seen.clear(); got = filing.decide(q, {**r, "sol": None}); row["sent_" + name] = sorted(short(i) for i in seen[0]); full = filing.decide(q, r); row["authorized_" + name] = {short(i): next(x["role"] for x in s if x["role"]) for i, s in full.items() if any(x["role"] for x in s)}
        except Exception as e: row["error"] = type(e).__name__      # an old format without the data the current rules need  # noqa: BLE001
        finally: engine.awaiting_second_review, engine.excluded_for_year = ask, new_rule
        rows.append(row)
    os.environ.pop(engine.SECOND_REVIEW); size = []; answer = lambda request: size.append(len(request.read())) or httpx.Response(400, json={"error": {"message": "offline"}}); chat = engine.ChatOpenAI; os.environ["OPENAI_API_KEY"] = "offline"
    engine.ChatOpenAI = lambda **k: chat(http_client=httpx.Client(transport=httpx.MockTransport(answer)), **k)      # the real request, stopped before it leaves this process
    def wire_bytes(model, *request):
        size.clear()
        try: engine.invoke(model, *request, {})
        except Exception: pass  # noqa: BLE001
        return size[0]
    def reserve(model, count, budget): a, b, _, _ = gate.RATES[model]; return ((count + 4096) * a + budget * b) / 1e9
    def cost(model, u, factor): a, b, _, _ = gate.RATES[model]; return (u["input_tokens"] * factor * a + u["output_tokens"] * b) / 1e9
    def plan(extra):
        """Every call of the run: model, whether its size depends on retrieval, bytes, output budget, usage. A new second review is assumed to answer with 2,000 tokens."""
        calls = []
        for q in report["questions"]:
            r = records.get(q["question_id"]) or {}
            if not (r.get("mini") or {}).get("usage"): continue
            m = next(x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"); steps = [(engine.MINI, True, ("none", 2600, engine.schema(len(r["candidates"])), engine.span.PROMPT, r["mini_input"]), r["mini"]["usage"])]
            if r.get("sol") or q["question_id"] in extra: years = {k: {"fiscal_year": 2025, "period_end": "2025-12-31"} for k in ("target", "prior")}; steps.append((engine.SOL, True, ("medium", 5200, engine.semantic.Review, engine.semantic.prompt, {"requirement": r["mini_input"]["required_evidence"][0]["description"], "passages": r["mini_input"]["passages"], "mini": m, "comparison_period": years}), (r.get("sol") or {}).get("usage") or {"input_tokens": r["mini"]["usage"]["input_tokens"], "output_tokens": 2000}))
            if (r.get("final") or {}).get("usage"): steps.append((engine.MINI, False, ("none", 2600, engine.EvidenceAnswer, engine.FINAL, r["final_input"]), r["final"]["usage"]))
            calls += [(model, grows, wire_bytes(model, *request), request[1], usage) for model, grows, request, usage in steps]
        return calls
    def peak(calls, factor):
        spent, top = 0.0, 0.0
        for model, grows, count, limit, usage in calls: f = factor if grows else 1; top = max(top, spent + reserve(model, count * f, limit)); spent += cost(model, usage, f)
        return [round(spent, 3), round(top, 3), len(calls)]
    try: extra = {x["question"] for x in rows if x.get("sent_after") and not x["second_review_saved"]}; calls = plan(extra); budget = {str(f): peak(calls, f) for f in FACTORS}
    except Exception as e: budget = {"error": f"{type(e).__name__}: {str(e)[:80]}"}  # noqa: BLE001
    finally: engine.ChatOpenAI = chat
    return rows, folder, budget


def main():
    runs = [k for k in read(EXP / "v1.2-layer3-integration/before.json")["composer_output"] if list((EXP / k).glob("*.html"))] + ["v1.2-sbux-second-review-live/live-SBUX"]
    with ProcessPoolExecutor(7) as ex: a = ex.submit(paid, 0); b = [ex.submit(retrieval, i) for i in range(len(FILINGS))]; got = list(ex.map(one, runs)); p, r = a.result(), dict(x.result() for x in b)
    rows = [x for g, _, _ in got for x in g]; ok = [x for x in rows if "error" not in x]; money = {f: b for _, f, b in got if "error" not in b and b["1"][2]}; new = lambda k: [x for x in ok if x["sent_" + k] and not x["second_review_saved"]]
    out = {"P": p, "R": r, "A": {"runs": len(got), "questions_with_a_first_review": len(rows), "cannot_be_decided_again": len(rows) - len(ok), "additional_second_reviews_before": len(new("before")), "additional_second_reviews_after": len(new("after")), "passages_now_sent": [{k: x[k] for k in ("run", "question", "second_review_saved", "sent_before", "sent_after")} for x in ok if x["sent_before"] != x["sent_after"]],
        "saved_decisions_that_change": [{k: x[k] for k in ("run", "question", "authorized_before", "authorized_after")} for x in ok if x["authorized_before"] != x["authorized_after"]]},
        "C": {"spent_and_highest_need_and_calls_by_input_factor": money, "highest_need": {k: max((v[k][1], f) for f, v in money.items()) for k in map(str, FACTORS)}, "runs_over_0.27": {k: sorted(f for f, v in money.items() if v[k][1] > 0.27) for k in map(str, FACTORS)}}}
    (HERE / "checks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({**out, "C": {k: v for k, v in out["C"].items() if not k.startswith("spent")}}, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
