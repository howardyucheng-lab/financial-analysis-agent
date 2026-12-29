"""The complete workflow with the changed engine, for Starbucks.   python replay.py  ->  replay.json.  No model call, no download.
1  the saved paid run (11 questions, second review on) again: records and four-category report must be the same, apart from the years added to the
   second model's input. Graph and command line. The saved second reviews never saw the years; the replay hands them over unchanged.
2  the revenue question with both switches on: the engine's own ranking on the saved vectors. The first review and the final answer are MADE UP (none exists
   for these candidates); the second review is the paid answer of v1.2-period-role-validation/. "prior year" = the same answer with period_matches false."""
import copy, json, subprocess, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]; LIVE = EXP / "v1.2-sbux-second-review-live/live-SBUX"; VALID = EXP / "v1.2-period-role-validation"; CACHE = EXP / "v1.2-retrieval-granularity/cache"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]


def one(job):
    case, entry, k, target = job; import numpy as np, pytest, s3_presentation as P, test_s3_langgraph_equivalence as T
    P.subprocess = types.SimpleNamespace(run=subprocess.run, TimeoutExpired=subprocess.TimeoutExpired, CREATE_NO_WINDOW=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = Path(target) / f"{case}-{entry}-{k}".replace(" ", "-"); saved = T.Replay(LIVE, "saved"); saved.output = out; calls, years = [], []
    def without_years(payload): years.append(payload.get("comparison_period")); return {a: b for a, b in payload.items() if a != "comparison_period"}
    def again(model, effort, budget, schema, prompt, payload, record):
        calls.append("sol" if model == T.app.SOL else "final" if schema is T.app.EvidenceAnswer else "mini"); return saved.invoke(model, effort, budget, schema, prompt, without_years(payload) if model == T.app.SOL else payload, record)
    def revenue(model, effort, budget, schema, prompt, payload, record):
        record.update(seconds=0.0, usage={"input_tokens": 0, "output_tokens": 0}, raw="", metadata={}); at = {p["text"]: p["index"] for p in payload.get("passages", [])}
        if schema is T.app.EvidenceAnswer: calls.append("final"); record["evidence_ids"] = [e["id"] for e in payload["evidence"]]; one_id, = [e["id"] for e in payload["evidence"] if short(e["id"]) == "p0279"]; return {"claims": [{"kind": "reported", "claim": "MADE-UP TEST SENTENCE: management names store growth and comparable sales.", "evidence_ids": [one_id]}], "open_questions": []}
        source = read(VALID / "runs" / f"SBUX-revenue-{k}.json")["answer"]; quote = source["claims"][0]["quote"]; index, = [i for text, i in at.items() if quote in text]
        if model == T.app.SOL: calls.append("sol"); years.append(payload["comparison_period"]); a = copy.deepcopy(source); a["claims"] = [{**a["claims"][0], "index": index, "period_matches": case != "prior year"}]; return a
        calls.append("mini"); return {"requirement_evaluations": [{"requirement_id": "R2", "status": "supported", "evidence_indices": [index], "reason": "made up"}], "links": [{"requirement_id": "R2", "evidence_index": index, "source_quote": quote, "role": "direct", "limitation": "", "source_basis": "consolidated"}], "passages": {f"p{i}": {"relevance": "highly_relevant" if i == index else "irrelevant", "reason": "made up", "limitation": ""} for i in at.values()}}
    z, q = np.load(CACHE / "SBUX.npz"), np.load(CACHE / "target-year-queries.npz"); table = dict(zip(map(str, q["texts"]), q["vectors"]))
    def vectors(client, texts, record): record.update(calls=0, tokens=0, seconds=0.0); return z["docs"] if len(texts) > 1 else np.asarray([table[texts[0]]], dtype=np.float32)
    own = case != "saved run"
    with pytest.MonkeyPatch.context() as m:
        m.setenv("SEC_USER_AGENT", "offline-replay"); m.setenv(P.SWITCH, "four"); m.setenv(T.app.SECOND_REVIEW, "on"); m.setenv(T.app.RETRIEVAL_F, "on" if own else "off"); m.delenv("OPENAI_API_KEY", raising=False)
        for module, name, value in ((T.app, "urlopen", saved.open_url), (T.one_click, "urlopen", saved.open_url), (T.app, "OpenAI", lambda **_: object()), (T.app, "embed", vectors if own else saved.embed), (T.app, "invoke", revenue if own else again)): m.setattr(module, name, value)
        def child(command, **_): (T.run_s3_graph if entry == "graph" else T.app).main(command[2:]); return types.SimpleNamespace(returncode=0)
        m.setattr(sys, "argv", ["run_s3_one_click.py", "SBUX", "--output", str(out), *(["--questions", "Q_REV_001"] if own else [])]); m.setattr(T.one_click.subprocess, "run", child); code = 0
        try: T.one_click.main()
        except SystemExit as e: code = e.code or 0
    records = {p.stem: read(p) for p in sorted(out.glob("Q_*.json"))}; four = {q["question_id"]: q for q in read(out / P.FILE)["questions"]} if (out / P.FILE).is_file() else {}      # the command line writes no four-category file
    r = {"exit_code": code, "calls_mini_sol_final": [calls.count(x) for x in ("mini", "sol", "final")], "years_stated_to_the_second_model": sum(bool(y) for y in years)}
    if own:
        x, v = records["Q_REV_001"], four["Q_REV_001"]; return job[:3], {**r, "candidates": [short(c["id"]) for c in x["candidates"]], "second_review": x.get("second_review"), "comparison_period": x["sol_input"]["comparison_period"], "authorized": {short(a["id"]): a["role"] for a in x.get("scope_authorization") or [] if a["role"]}, "excluded_for_the_year": x.get("prior_period_excluded_evidence"), "status": x["status"],
            "report": {"cause": v["cause"], "explanations": [{x: y for x, y in e.items() if x in ("id", "support", "quotes", "scope")} for e in v["explanations"]], "open_points": [{a: b for a, b in g.items() if a in ("id", "reason", "text", "used_by_run")} for g in v["gaps"]]}, "error": x.get("error") or x.get("evaluation_error")}
    def plain(x): x = T.stable(x); (x.get("sol_input") or {}).pop("comparison_period", None); return x
    saved_four = {q["question_id"]: q for q in read(LIVE / P.FILE)["questions"]} if (LIVE / P.FILE).is_file() else {}
    return job[:3], {**r, "questions": len(records), "records_that_differ": [q for q in saved.source if plain(records[q]) != plain(saved.source[q])], "four_category_answers_that_differ": [q for q in saved_four if saved_four[q] != four.get(q)] if four else "not written by this entry", "four_category_file_in_the_saved_run": bool(saved_four), "authorized": {q: {short(a["id"]): a["role"] for a in x.get("scope_authorization") or [] if a["role"]} for q, x in records.items()}}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [("saved run", "graph", 0, tmp), ("saved run", "cli", 0, tmp), *[("both switches", "graph", k, tmp) for k in (1, 2, 3)], ("prior year", "graph", 1, tmp)]
        with ProcessPoolExecutor(6) as ex: out = {" / ".join(map(str, k)): v for k, v in ex.map(one, jobs)}
    (HERE / "replay.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
