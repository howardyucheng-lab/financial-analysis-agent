"""The complete workflow (question selection to report) with S3_SECOND_REVIEW off and on, for SBUX, MDLZ and UNP.
python replay.py  ->  replay.json.  Nothing is downloaded and no model is called: SEC files, first reviews and older second reviews are
the saved ones; the new second reviews are the paid answers of v1.2-layer2-second-review/ (three per question, so three replays).
Limit: where the evidence of a question changed, no final answer was ever written for it; the saved final answer stands in for it, without sentences
that cite a passage which is no longer evidence."""
import copy, hashlib, json, os, subprocess, sys, tempfile, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]; PAID = EXP / "v1.2-layer2-second-review"
RUNS = {"SBUX": ("demo-sbux/live-SBUX", {"Q_REV_001": "SBUX-revenue", "Q_OCF_001": "SBUX-cash-flow"}), "MDLZ": ("bc62-mdlz-e2e-attempt2/live-MDLZ", {"Q_REV_001": "MDLZ-revenue-A"}), "UNP": ("final-e2e/live-UNP", {"Q_OCF_001": "UNP-cash-flow"})}
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]


def one(job):
    ticker, mode, k, entry, target = job; import pytest, s3_presentation as P, test_s3_langgraph_equivalence as T
    P.subprocess = types.SimpleNamespace(run=subprocess.run, TimeoutExpired=subprocess.TimeoutExpired, CREATE_NO_WINDOW=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    folder, paid = RUNS[ticker]; out = Path(target) / f"{ticker}-{mode}-{k}-{entry}"; saved = T.Replay(EXP / folder, "saved"); saved.output = out; calls, stand_in, now = [], [], [None]
    def invoke(model, effort, budget, schema, prompt, payload, record):
        phase = "final" if schema is T.app.EvidenceAnswer else "sol" if model == T.app.SOL else "mini"
        if phase == "mini": now[0], = [q for q, r in saved.source.items() if r.get("mini_input") == payload]
        qid = now[0] if phase != "final" else next((q for q, r in saved.source.items() if r.get("final_input") == payload), now[0]); calls.append([phase, qid, len(json.dumps(payload))])
        if phase == "sol" and "sol" not in saved.source[qid]:
            assert mode != "off", "a second review that the saved run did not have"
            if mode == "fail": raise TimeoutError("stub: the second model does not answer")
            r = saved.source[qid]; m, = [x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2"]; assert payload == {"requirement": r["mini_input"]["required_evidence"][0]["description"], "passages": r["mini_input"]["passages"], "mini": m}, "not the input that was paid for"
            a = read(PAID / "runs" / f"{paid[qid]}-{k}.json"); record.update(usage=a["usage"], seconds=0.0, raw="", metadata={"model_name": T.app.SOL}); return copy.deepcopy(a["answer"])
        if phase == "final" and saved.source[qid].get("final_input") != payload:
            assert mode == "on"; stand_in.append(qid); f = saved.source[qid]["final"]; record.update({x: copy.deepcopy(v) for x, v in f.items() if x != "parsed"}); answer = copy.deepcopy(f["parsed"]) if "parsed" in f else json.loads(f["raw"]); have = {e["id"] for e in payload["evidence"]} | {x["metric_id"] for x in payload["financial_context"]}
            answer["claims"] = [c for c in answer["claims"] if set(c["evidence_ids"]) <= have]; return answer      # a sentence that cites a passage no longer in evidence is left out; the engine would refuse it
        return saved.invoke(model, effort, budget, schema, prompt, payload, record)
    with pytest.MonkeyPatch.context() as m:
        m.setenv("SEC_USER_AGENT", "offline-replay"); m.setenv(P.SWITCH, "four"); m.setenv(T.app.SECOND_REVIEW, "off" if mode == "off" else "on"); m.delenv("OPENAI_API_KEY", raising=False)
        for module, name, value in ((T.app, "urlopen", saved.open_url), (T.one_click, "urlopen", saved.open_url), (T.app, "OpenAI", lambda **_: object()), (T.app, "embed", saved.embed), (T.app, "invoke", invoke)): m.setattr(module, name, value)
        def child(command, **_): (T.run_s3_graph if entry == "graph" else T.app).main(command[2:]); return types.SimpleNamespace(returncode=0)
        m.setattr(sys, "argv", ["run_s3_one_click.py", ticker, "--output", str(out)]); m.setattr(T.one_click.subprocess, "run", child); code = 0
        try: T.one_click.main()
        except SystemExit as e: code = e.code or 0; assert mode == "fail", code      # the engine ends with code 1 when a review failed; its files are complete
    name = out.name; clean = lambda p: json.dumps(T.stable(read(p)), sort_keys=True).replace(name, ticker); records = {p.stem: read(p) for p in sorted(out.glob("Q_*.json"))}; four = {q["question_id"]: q for q in read(out / P.FILE)["questions"]} if (out / P.FILE).is_file() else {}
    nodes = {q["question_id"]: q["nodes"] for q in read(out / "workflow-trace.json")["questions"]} if (out / "workflow-trace.json").is_file() else {}
    return job[:4], {"exit_code": code, "records": {q: hashlib.sha256(clean(out / f"{q}.json").encode()).hexdigest() for q in records}, "same_as_saved": [q for q in records if T.stable(records[q]) == T.stable(saved.source.get(q))], "calls": calls, "stand_in_final_answers": stand_in, "nodes": nodes, "error": {q: r["evaluation_error"] for q, r in records.items() if "evaluation_error" in r},
        "second_review": {q: [short(i) for i in r["second_review"]["passages"]] for q, r in records.items() if "second_review" in r}, "authorized": {q: {short(a["id"]): a["role"] for a in r.get("scope_authorization") or [] if a["role"]} for q, r in records.items()},
        "report": {q: {"cause": v["cause"], "supported_block": [[short(x["id"]), x["support"]] for x in v["explanations"]], "waiting_block": [[short(g["id"]), g["reason"]] for g in v["gaps"] if g.get("id") and (g.get("used_by_run") or short(g["id"]) in ("p0272", "p0338", "p0343", "p0327", "p0265"))]} for q, v in four.items()}}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [(t, m, k, "graph", tmp) for t in RUNS for m, ks in (("off", (1,)), ("on", (1, 2, 3)), ("fail", (1,))) for k in ks] + [("SBUX", "on", 1, "cli", tmp), ("UNP", "on", 1, "cli", tmp)]
        with ProcessPoolExecutor(7) as ex: got = dict(ex.map(one, jobs))
    out = {}
    for t, (folder, paid) in RUNS.items():
        off = got[t, "off", 1, "graph"]; on = [got[t, "on", k, "graph"] for k in (1, 2, 3)]; fail = got[t, "fail", 1, "graph"]; count = lambda r, p: sum(c[0] == p for c in r["calls"])
        changed = [sorted(q for q in off["records"] if r["records"].get(q) != off["records"][q]) for r in on]
        out[t] = {"saved_run": folder, "number_of_questions": len(off["records"]), "off": {"records_equal_to_the_saved_run": len(off["same_as_saved"]), "calls_mini_sol_final": [count(off, p) for p in ("mini", "sol", "final")]},
            "on": {"questions_that_changed": changed, "expected": sorted(paid), "calls_mini_sol_final": [[count(r, p) for p in ("mini", "sol", "final")] for r in on], "second_review_recorded": [r["second_review"] for r in on], "stand_in_final_answers": [r["stand_in_final_answers"] for r in on], "errors": [r["error"] for r in on], "authorized_without_a_second_review": [sorted(q for q, a in r["authorized"].items() if a and "sol" not in r["nodes"][q]) for r in on]},
            "questions": {q: {"off": {"authorized": off["authorized"][q], "report": off["report"].get(q)}, "on": [{"authorized": r["authorized"][q], "report": r["report"].get(q), "nodes": r["nodes"][q]} for r in on], "second_model_does_not_answer": {"authorized": fail["authorized"][q], "error": fail["error"].get(q), "report": fail["report"].get(q)}} for q in sorted(paid)},
            "second_model_does_not_answer": {"every_question_saved": len(fail["records"]) == len(off["records"]), "exit_code": fail["exit_code"], "report_written": bool(fail["report"]), "other_questions_changed": sorted(q for q in off["records"] if q not in paid and fail["records"].get(q) != off["records"][q])}}
        if (t, "on", 1, "cli") in got: out[t]["cli_records_equal_to_the_graph"] = got[t, "on", 1, "cli"]["records"] == on[0]["records"]
    (HERE / "replay.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
