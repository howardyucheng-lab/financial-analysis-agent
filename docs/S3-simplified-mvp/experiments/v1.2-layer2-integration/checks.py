"""Every saved run, without a model call.  python checks.py  ->  checks.json
A  which questions the new condition sends to the second review, compared with the engine's own decision without it
B  the four-category file is the same whether the switch is on or off (it reads saved results)
C  the spending gate of a Live run (USD 0.20 per run): highest amount committed plus reserved, before and after the change"""
import copy, json, os, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); short = lambda i: i.split("-")[-1]


def one(folder):
    import httpx, run_s3_mvp as engine, s3_acceptance_budget as gate, s3_authorization_recheck as again, s3_presentation as P; from s3_report_composer import compose_run
    d = EXP / folder; report = compose_run(d); records = {p.stem: read(p) for p in sorted(d.glob("Q_*.json"))}; rows, views = [], []; os.environ.pop(engine.SECOND_REVIEW, None)
    filing = again._Filing(d, report); seen, route = [], []; ask = engine.awaiting_second_review
    def spy(ctx): seen.append(ask(ctx)); route.append(bool(ctx.rec["routing"]["T2"] or ctx.rec["routing"]["T3"] or ctx.rec.get("semantic_risk"))); return seen[-1]
    for q in report["questions"]:
        r = records.get(q["question_id"]) or {}
        if not (r.get("mini") or {}).get("parsed"): continue
        row = {"run": folder, "question": q["question_id"], "second_review_before": bool(r.get("sol"))}; first = {**r, "sol": None}
        try:
            for value in ("off", "on"):
                os.environ[engine.SECOND_REVIEW] = value; engine.awaiting_second_review = spy; seen.clear(); got = filing.decide(q, first); row[value] = [short(i) for i in seen[0]]; row["older_route"] = route[-1]; row["authorized_" + value] = sorted(short(i) for i, v in got.items() if any(x["role"] for x in v))
        except Exception as e: row["error"] = type(e).__name__      # an old format without the data the current rules need  # noqa: BLE001
        finally: engine.awaiting_second_review = ask; os.environ.pop(engine.SECOND_REVIEW, None)
        rows.append(row)
    for value in ("off", "on"): os.environ[engine.SECOND_REVIEW] = value; views.append(P.dumps(P.build(d, report)))
    os.environ.pop(engine.SECOND_REVIEW)
    size = []; answer = lambda request: size.append(len(request.read())) or httpx.Response(400, json={"error": {"message": "offline"}}); chat = engine.ChatOpenAI; os.environ["OPENAI_API_KEY"] = "offline"
    engine.ChatOpenAI = lambda **k: chat(http_client=httpx.Client(transport=httpx.MockTransport(answer)), **k)      # the real request, stopped before it leaves this process
    def reserve(model, *request):
        size.clear()
        try: engine.invoke(model, *request, {})
        except Exception: pass  # noqa: BLE001
        a, b, _, _ = gate.RATES[model]; return ((size[0] + 4096) * a + request[1] * b) / 1e9
    def cost(model, u): a, b, _, _ = gate.RATES[model]; return (u["input_tokens"] * a + u["output_tokens"] * b) / 1e9
    def peak(extra):
        spent, top, calls = 0.0, 0.0, 0
        for q in report["questions"]:
            r = records.get(q["question_id"]) or {}
            if not (r.get("mini") or {}).get("usage"): continue
            new = q["question_id"] in extra; m = next(x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2")
            steps = [(engine.MINI, ("none", 2600, engine.schema(len(r["candidates"])), engine.span.PROMPT, r["mini_input"]), r["mini"]["usage"])]
            if r.get("sol") or new: steps.append((engine.SOL, ("medium", 5200, engine.semantic.Review, engine.semantic.prompt, {"requirement": r["mini_input"]["required_evidence"][0]["description"], "passages": r["mini_input"]["passages"], "mini": m}), (r.get("sol") or {}).get("usage") or {"input_tokens": 3200, "output_tokens": 900}))      # above the mean of the 18 paid answers
            if (r.get("final") or {}).get("usage"): steps.append((engine.MINI, ("none", 2600, engine.EvidenceAnswer, engine.FINAL, r["final_input"]), r["final"]["usage"]))
            for model, request, usage in steps: top = max(top, spent + reserve(model, *request)); spent += cost(model, usage); calls += 1
        return [round(spent, 3), round(top, 3), calls]
    try: budget = {"before": peak(set()), "after": peak({x["question"] for x in rows if x.get("on") and not x["second_review_before"]})}
    except Exception as e: budget = {"error": f"{type(e).__name__}: {str(e)[:80]}"}  # noqa: BLE001
    finally: engine.ChatOpenAI = chat
    return folder, rows, views[0] == views[1], budget


def main():
    runs = [k for k in read(EXP / "v1.2-layer3-integration/before.json")["composer_output"] if list((EXP / k).glob("*.html"))]
    with ProcessPoolExecutor(7) as ex: got = list(ex.map(one, runs))
    rows = [r for _, x, _, _ in got for r in x]; ok = [r for r in rows if "error" not in r]; new = [r for r in ok if r["on"] and not r["second_review_before"]]; money = {f: b for f, _, _, b in got if "error" not in b and b["before"][2]}
    out = {"runs": len(got), "questions_with_a_first_review": len(rows), "cannot_be_decided_again": [[r["run"], r["question"], r["error"]] for r in rows if "error" in r],
        "A_off_sends_nothing": sum(not r["off"] for r in ok) == len(ok), "A_decision_without_a_second_review_is_the_same_with_the_switch_on": [r for r in ok if r["authorized_off"] != r["authorized_on"]], "A_questions_with_a_passage_the_rules_would_authorize": sum(bool(r["authorized_off"]) for r in ok), "A_of_these_reviewed_by_an_older_route": sum(bool(r["authorized_off"]) and r["older_route"] for r in ok), "A_of_these_reviewed_by_the_new_condition": sum(bool(r["on"]) for r in ok), "A_not_sent_exactly_when_needed": [r for r in ok if sorted(r["on"]) != ([] if r["older_route"] else r["authorized_off"])],
        "A_second_review_before": sum(r["second_review_before"] for r in ok), "A_additional_second_reviews": len(new), "A_additional_by_question": Counter(r["question"] for r in new), "A_most_in_one_run": max(Counter(r["run"] for r in new).values()), "A_additional": [[r["run"], r["question"], r["on"]] for r in new],
        "B_four_category_file_identical": sum(same for _, _, same, _ in got), "C_spent_and_highest_need_and_calls": money, "C_runs_over_0.20_before": sorted(f for f, b in money.items() if b["before"][1] > 0.20), "C_runs_over_0.20_after": sorted(f for f, b in money.items() if b["after"][1] > 0.20), "C_not_computed": {f: b for f, _, _, b in got if "error" in b}, "C_limit_that_every_run_would_fit": max(b["after"][1] for b in money.values())}
    (HERE / "checks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in out.items() if k != "A_additional"}, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
