"""Step 2 of BC-88: the complete workflow with the new requirement text, for Starbucks.   python replay.py  ->  replay.json.  No model call, no download.
Source: the paid run of 2026-12-27 in which BC-88 was found (11 questions, second review and retrieval F on). The other ten questions get their saved
answers. The net margin question gets the paid answers of the check in v1.2-net-margin-attribution/, which were given for exactly this input:
  new text              answers of group B (first review; the second review is asked only if the engine sends the question on)
  forced second review  the first review of the paid run, which does send the question on, and the second review of group B
  made-up sentence      groups D and E: one sentence of the filing is replaced by one written for the check; the final answer is MADE UP, because none exists"""
import copy, hashlib, json, subprocess, sys, tempfile, types  # noqa: E401
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]
LIVE, PAID, QID = EXP / "v1.2-sbux-year-and-retrieval-live/live-SBUX", EXP / "v1.2-net-margin-attribution", "Q_NPM_001"; WRONG = "because total net revenues increased"
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]; digest = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()  # noqa: E731
FROZEN = read(PAID / "FREEZE.json"); NEW, MADE = FROZEN["requirement_new"], FROZEN["made_up_sentences_not_from_any_filing"]


def one(job):
    case, group, entry, k, target = job; import pytest, s3_presentation as P, test_s3_langgraph_equivalence as T; app = T.app; assert app.DIRECT_REQUIREMENT[QID] == NEW
    P.subprocess = types.SimpleNamespace(run=subprocess.run, TimeoutExpired=subprocess.TimeoutExpired, CREATE_NO_WINDOW=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = Path(target) / f"{group}-{entry}-{k}-{case}".replace(" ", "-"); saved = T.Replay(LIVE, "saved"); saved.output = out; paid = read(PAID / "runs" / f"{group}-{k}.json"); question = saved.source[QID]["mini_input"]["question"]; calls = []; same_input = []
    if group in MADE:
        old, = {c["text"] for r in saved.source.values() for c in r.get("candidates", []) if short(c["id"]) == "p0286"}; url = saved.meta["target"]["source_url"]; page = saved.sec[url].decode("utf-8"); start = page.index("Depreciation and amortization expenses as a percentage of total net revenues increased 30 basis points,"); end = page.index("primarily due to deleverage.", start) + len("primarily due to deleverage."); assert end - start < 500
        saved.sec[url] = (page[:start] + MADE[group] + page[end:]).encode("utf-8"); [c.update(text=MADE[group]) for r in saved.source.values() for c in r.get("candidates", []) if c["text"] == old]
    def invoke(model, effort, budget, schema, prompt, payload, record):
        phase = "final" if schema is app.EvidenceAnswer else "sol" if model == app.SOL else "mini"
        if payload.get("question") != question and payload.get("requirement") != NEW: return saved.invoke(model, effort, budget, schema, prompt, payload, record)
        calls.append(phase); record.update(seconds=0.0, usage={"input_tokens": 0, "output_tokens": 0}, raw="", metadata={})
        if phase == "mini": same_input.append(digest(payload) == FROZEN["frozen_before_any_call"]["inputs"][group]); return copy.deepcopy(saved.source[QID]["mini"]["parsed"] if case == "forced second review" else paid["mini"])
        if phase == "sol": assert set(payload) == {"requirement", "passages", "mini", "comparison_period"}; return copy.deepcopy(paid["sol"])
        assert group in MADE, "the final answer must not be requested"; source, = [e["id"] for e in payload["evidence"] if short(e["id"]) == "p0286"]; return {"claims": [{"kind": "reported", "claim": "MADE-UP TEST SENTENCE.", "evidence_ids": [source]}], "open_questions": []}
    with pytest.MonkeyPatch.context() as m:
        for name, value in (("SEC_USER_AGENT", "offline-replay"), (P.SWITCH, "four"), (app.SECOND_REVIEW, "on"), (app.RETRIEVAL_F, "on")): m.setenv(name, value)
        m.delenv("OPENAI_API_KEY", raising=False)
        for module, name, value in ((app, "urlopen", saved.open_url), (T.one_click, "urlopen", saved.open_url), (app, "OpenAI", lambda **_: object()), (app, "embed", saved.embed), (app, "invoke", invoke)): m.setattr(module, name, value)
        def child(command, **_): (T.run_s3_graph if entry == "graph" else app).main(command[2:]); return types.SimpleNamespace(returncode=0)
        m.setattr(sys, "argv", ["run_s3_one_click.py", "SBUX", "--output", str(out), *([] if case == "new text" else ["--questions", QID])]); m.setattr(T.one_click.subprocess, "run", child); code = 0
        try: T.one_click.main()
        except SystemExit as e: code = e.code or 0
    records = {p.stem: read(p) for p in sorted(out.glob("Q_*.json"))}; r = records[QID]; composer = out / "composer/investigation-report.json"; report = read(composer) if composer.is_file() else None; four = {q["question_id"]: q for q in read(out / P.FILE)["questions"]} if (out / P.FILE).is_file() else None
    plain = lambda x: {a: b for a, b in T.stable(x).items() if a != "retrieval_f"}      # which headings were left out depends on the full ranking, which the saved run does not hold  # noqa: E731
    row = {"exit_code": code, "questions": len(records), "first_input_equals_the_paid_check": same_input, "calls_for_net_margin": calls, "requirement_in_the_record": r["mini_input"]["required_evidence"][0]["description"] == NEW == next(x["description"] for x in r["registry"]["requirements"] if x["requirement_id"] == "R2"),
           "authorized": {short(a["id"]): a["role"] for a in r.get("scope_authorization") or [] if a["role"]}, "claims_of_the_final_model": [c["claim"] for c in r["claims"]], "error": r.get("error") or r.get("evaluation_error"), "wrong_sentence_in_any_saved_file": sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.suffix in (".json", ".md") and p.name != "SBUX.json" and WRONG in p.read_text(encoding="utf-8"))}
    if len(records) > 1: row["other_questions_that_differ_from_the_paid_run"] = [q for q in saved.source if q != QID and plain(records[q]) != plain(saved.source[q])]
    if report: q, = [x for x in report["questions"] if x["question_id"] == QID]; row["original_report"] = {"status": q["display_status"], "explanations": len(q["authorized_explanations"])}
    if four: q = four[QID]; row["four_category_report"] = {"reason": q["cause"], "explanations_of_net_margin": [[short(e["id"]), e["support"]] for e in q["explanations"]], "related": {x["subject"]: x["state"] for x in q["related_explanations"]}}
    return f"{case} / {group}-{k} / {entry}", row


def main():
    assert any(WRONG in p.read_text(encoding="utf-8") for p in (LIVE / "report.md", LIVE / "composer/investigation-report.json")), "the paid run must hold the wrong sentence"
    with tempfile.TemporaryDirectory() as tmp:
        jobs = [("new text", "B", "graph", k, tmp) for k in (1, 2, 3)] + [("new text", "B", "cli", 1, tmp)] + [("forced second review", "B", "graph", k, tmp) for k in (1, 2, 3)] + [("made-up sentence", g, "graph", k, tmp) for g in "DE" for k in (1, 2, 3)]
        with ProcessPoolExecutor(7) as ex: out = dict(ex.map(one, jobs))
    (HERE / "replay.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); [print(k, json.dumps(v, ensure_ascii=False)) for k, v in out.items()]


if __name__ == "__main__": main()
