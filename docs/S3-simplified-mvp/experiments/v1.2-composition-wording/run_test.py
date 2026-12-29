"""BC-97, small test: do two more sentences in the requirement keep the second model from taking what an amount CONTAINS for the reason of its
CHANGE, without refusing right explanations? The engine, the system prompt and the answer fields are not changed; only the requirement differs.
Filings seen before: a result here can support a wording, it cannot prove that it works for new companies.
  python run_test.py preflight            no model call: inputs, scoring of made-up answers, cost, freeze
  python run_test.py run --cap-usd 0.60   PAID, only after approval
  python run_test.py score                no model call -> results.json"""
import collections
import hashlib
import json
import os
import shutil
import sys
import tempfile
import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[3]
os.environ.update(S3_SECOND_REVIEW="on", S3_MEASURE_CHECK="on")
sys.path[:0] = [str(EXP / "v1.2-measure-check")]
import decide_again as D  # noqa: E402  (also puts scripts/, src/ and the earlier experiments on the path)
import run_s3_mvp as engine  # noqa: E402
import s3_authorization_recheck as recheck  # noqa: E402

CAP, RATE_IN, RATE_OUT, BUDGET, THREADS = 0.60, 2.5, 10.0, 5200, 3
PER_TOKEN = 3.9  # characters per input token, for the estimate only
OUTPUT = 900     # answer tokens per call: more than the mean of the five saved answers of the three-company test (715)
M = engine.measure_check
ADDED = ("Saying what the amount of a year contains is not a reason for its change: if a passage only states that {0} of one year contains an item, and does "
         "not itself link that item to the change between the years, the support is none. An item that the filing itself says raised, lowered or affected {0} "
         "compared with the other year is a reason, even if it explains only part of the change.")
NEW = "v1.2-three-company-test/runs/live-"
CASES = {  # name: (saved run, question, answers with today's text, answers with the new text, must be accepted, must be refused)
    "MLM-operating-income": (NEW + "MLM", "Q_OPI_001", 4, 5, [], ["p0473"]),       # the error: "The 2024 amount included a gain"
    "RCL-interest": (None, "Q_INT_001", 2, 3, [], ["p0429"]),                      # "For 2024, includes 119 million of inducement expense"
    "MMM-operating-income": (NEW + "MMM", "Q_OPI_001", 2, 4, ["p0202"], []),       # "included an increase in net costs ... impacting operating income"
    "MLM-interest": (NEW + "MLM", "Q_INT_001", 0, 2, ["p0474"], []),
    "SLB-revenue": (NEW + "SLB", "Q_REV_001", 0, 2, ["p0235"], []),
    "SBUX-operating-income": ("v1.2-sbux-year-and-retrieval-live/live-SBUX", "Q_OPI_001", 0, 2, [], ["p0273"]),  # reasons of the margin: stays refused
    "SBUX-operating-margin": ("v1.2-sbux-year-and-retrieval-live/live-SBUX", "Q_OPM_001", 0, 2, ["p0273"], []),
    "MDLZ-operating-income": ("bc62-mdlz-e2e-attempt2/live-MDLZ", "Q_OPI_001", 0, 2, ["p0351"], ["p0352"]),
    "RTX-operating-income": ("v1.2-e2e-paired/runs/primary/F-forced-RTX", "Q_OPI_001", 0, 2, ["p0305"], []),
}
ERROR, HARD = ("MLM-operating-income", "p0473"), ("MMM-operating-income", "p0202")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def jobs():
    """The case with the error first, both texts in turn, so that a stop at the cap leaves pairs."""
    for name, (_, _, today, new, _, _) in CASES.items():
        for k in range(1, max(today, new) + 1):
            yield from ((name, text, k) for text, n in (("today", today), ("new", new)) if k <= n)


def record(name):
    folder, qid = CASES[name][:2]
    if folder:
        return read(EXP / folder / f"{qid}.json")
    import run_validation as V
    return V.record("RCL-interest")


def sent(name, text):
    """What the engine's own question_sol sends for this record, intercepted; the new text only adds to the requirement."""
    r, qid, got, keep = record(name), CASES[name][1], {}, engine.invoke
    os.environ["S3_MEASURE_CHECK"] = "on"

    def stop(model, effort, budget, output, prompt, payload, rec):
        got.update(model=model, effort=effort, budget=budget, output=output, prompt=prompt, payload=payload)
        raise InterruptedError
    first = next(x for x in r["mini"]["parsed"]["requirement_evaluations"] if x["requirement_id"] == "R2")
    asked = next(x["description"] for x in r["mini_input"]["required_evidence"] if x["requirement_id"] == "R2")
    ctx = SimpleNamespace(qid=qid, descriptions=asked, inputs=r["mini_input"], m=first, rec={}, args=SimpleNamespace(fiscal_metadata=r["fiscal_metadata"]))
    engine.invoke = stop
    try:
        engine.question_sol(ctx)
    except InterruptedError:
        pass
    finally:
        engine.invoke = keep
    assert (got["model"], got["effort"], got["budget"]) == (engine.SOL, "medium", BUDGET) and "comparison_period" in got["payload"]
    if str(CASES[name][0]).startswith(NEW):
        assert got["payload"] == r["sol_input"], f"{name}: not the input of the saved run"
    if text == "new":
        got["payload"] = {**got["payload"], "requirement": f"{got['payload']['requirement']} {ADDED.format(M.IN_WORDS[M.ASKED[qid]])}"}
    return got


def filing_of(name):
    folder, qid = CASES[name][:2]
    if not folder:
        import run_validation as V
        f = V.filing("RCL")
        f.page = V.EXP / V.FILINGS["RCL"][0] / "RCL-prior-10k.html"
        return f
    folder = EXP / folder
    ticker = read(folder / "settings.json")["ticker"]
    return recheck._Filing(folder, {"ticker": ticker, "filing": read(folder / "structured.json").get("filing")})


def score_case(job):
    """For every answer and passage: what the model says, and whether all rules of the program accept it."""
    name, folder = job
    _, qid, _, _, good, bad = CASES[name]
    f, r, rows = filing_of(name), record(name), []
    question = {"question_id": qid, "question": r["mini_input"]["question"]}
    at = {i: D.short(c["id"]) for i, c in enumerate(r["candidates"], 1)}
    for text in ("today", "new"):
        payload = sent(name, text)["payload"]
        for path in sorted(Path(folder).glob(f"{name}-{text}-*.json")):
            saved = read(path)
            row = {"case": name, "text": text, "replicate": saved["replicate"], "error": saved["error"], "passages": {}}
            if saved["answer"]:
                said = collections.defaultdict(list)
                for c in saved["answer"]["claims"]:
                    said[at.get(c["index"])].append({k: c[k] for k in ("support", "basis", "period_matches", "reason")})
                rules = D.both(f, question, {**r, "sol": {"parsed": saved["answer"]}, "sol_input": payload})
                row["passages"] = {p: {"model_accepts": any(x["support"] in ("direct", "partial") for x in said.get(p, [])),
                                       "accepted": bool((rules.get(p, {}).get("new") or [None])[0]), "said": said.get(p, [])} for p in good + bad}
                row["others_accepted"] = sorted(p for p, v in rules.items() if (v.get("new") or [None])[0] and p not in good + bad)
            rows.append(row)
    return rows


def summary(rows):
    def share(name, p, text, what):
        mine = [r["passages"][p][what] for r in rows if r["case"] == name and r["text"] == text and r["passages"]]
        return [sum(mine), len(mine)]
    out = {}
    for text in ("today", "new"):
        out[text] = {kind: {f"{n} {p}": {w: share(n, p, text, w) for w in ("model_accepts", "accepted")} for n, c in CASES.items() for p in c[place] if share(n, p, text, "accepted")[1]}
                     for kind, place in (("right", 4), ("wrong", 5))}
    new, old = out["new"], out["today"]
    hard, before = new["right"].get(" ".join(HARD), {"accepted": [0, 0]})["accepted"], old["right"].get(" ".join(HARD), {"accepted": [0, 0]})["accepted"]
    others = [v["accepted"] for k, v in new["right"].items() if k != " ".join(HARD)]
    done = collections.Counter((r["case"], r["text"]) for r in rows if r["passages"])
    out["criteria"] = {
        "K0 today's text shows the error in at least 2 answers (otherwise nothing can be compared)": old["wrong"].get(" ".join(ERROR), {"accepted": [0]})["accepted"][0] >= 2,
        "K1 new text: no answer of the model accepts what an amount contains, and no wrong passage passes the rules": all(v["model_accepts"][0] == 0 for k, v in new["wrong"].items() if k.split()[1] in ("p0473", "p0429")) and all(v["accepted"][0] == 0 for v in new["wrong"].values()),
        "K2 new text: every right passage is accepted every time": all(a == n for a, n in others) and bool(others),
        "K3 new text: 3M is accepted in at least 3 of 4 answers and not less often than with today's text": hard[0] >= 3 and bool(before[1]) and hard[0] / hard[1] >= before[0] / before[1],
        "K4 every planned answer exists, no failed call": all(done[(n, t)] == c for n, x in CASES.items() for t, c in (("today", x[2]), ("new", x[3]))) and not any(r["error"] for r in rows)}
    out["others_accepted"] = {f"{r['case']} {r['text']} {r['replicate']}": r["others_accepted"] for r in rows if r.get("others_accepted")}
    return out


def scored(folder):
    with ProcessPoolExecutor(3) as ex:
        rows = [r for group in ex.map(score_case, [(n, str(folder)) for n in CASES]) for r in group]
    return rows, summary(rows)


def fingerprint():
    return {**{n: sha((HERE / n).read_bytes().replace(b"\r\n", b"\n")) for n in ("PLAN.zh-TW.md", "run_test.py")}, "rule_files": recheck.rule_files(),
            "system_prompt": sha(engine.semantic.prompt.encode()), "added_sentences": sha(ADDED.encode())}


def made_up(name, careful):
    """An answer that quotes every judged passage. The careful one supports the right ones only."""
    _, qid, _, _, good, bad = CASES[name]
    r = record(name)
    return {"target_basis": "x", "status": "partial", "reason": "made up", "claims": [
        {"index": i, "basis": M.ASKED[qid], "quote": c["text"], "period_matches": True, "reason": "made up", "support": "partial" if not careful or D.short(c["id"]) in good else "none"}
        for i, c in enumerate(r["candidates"], 1) if D.short(c["id"]) in good + bad]}


def size(call):
    return (len(json.dumps(call["payload"], ensure_ascii=False)) + len(call["prompt"])) / PER_TOKEN


def preflight():
    inputs = {n: {t: sent(n, t) for t in ("today", "new")} for n in CASES}
    for n, x in inputs.items():
        a, b = x["today"]["payload"], x["new"]["payload"]
        assert {k for k in a if a[k] != b[k]} == {"requirement"} and b["requirement"].startswith(a["requirement"]) and x["today"]["prompt"] == x["new"]["prompt"], n
        have = {D.short(c["id"]) for c in record(n)["candidates"]}
        assert set(CASES[n][4] + CASES[n][5]) <= have, n
    results = {}
    for label, careful in (("as hoped", {"today": False, "new": True}), ("no effect", {"today": False, "new": False}), ("refuses everything", {"today": False, "new": None})):
        tmp = Path(tempfile.mkdtemp())
        for n, t, k in jobs():
            answer = made_up(n, careful[t] is not False)
            if careful[t] is None:
                answer["claims"] = [{**c, "support": "none"} for c in answer["claims"]]
            write(tmp / f"{n}-{t}-{k}.json", {"replicate": k, "answer": answer, "error": None})
        rows, results[label] = scored(tmp)
        shutil.rmtree(tmp)
        print(label, list(results[label]["criteria"].values()), flush=True)
    assert list(results["as hoped"]["criteria"].values()) == [True] * 5, results["as hoped"]
    assert not results["no effect"]["criteria"][next(k for k in results["no effect"]["criteria"] if k.startswith("K1"))]
    assert [v for k, v in results["refuses everything"]["criteria"].items() if k[:2] in ("K2", "K3")] == [False, False]
    calls = list(jobs())
    cost = sum(size(inputs[n][t]) * RATE_IN + OUTPUT * RATE_OUT for n, t, _ in calls) / 1e6
    write(HERE / "FREEZE.json", {"frozen_before_any_call": fingerprint(), "calls": len(calls), "estimated_usd": round(cost, 3), "cap_usd": CAP,
                                 "inputs": {n: {t: sha(x[t]["payload"]) for t in x} for n, x in inputs.items()}})
    print("calls", len(calls), collections.Counter(t for _, t, _ in calls), "| estimated USD", round(cost, 3), "| cap", CAP)
    print(inputs["MLM-operating-income"]["new"]["payload"]["requirement"])


def run():
    from dotenv import load_dotenv
    frozen, ledger = read(HERE / "FREEZE.json"), HERE / "llm-ledger.json"
    assert frozen["frozen_before_any_call"] == fingerprint(), "changed after the freeze"
    assert sys.argv[2:3] == ["--cap-usd"] and float(sys.argv[3]) == frozen["cap_usd"] == CAP, "the approved cap must be typed in"
    assert not ledger.exists(), "already run"
    inputs = {(n, t): sent(n, t) for n in CASES for t in ("today", "new")}
    assert all(sha(x["payload"]) == frozen["inputs"][n][t] for (n, t), x in inputs.items()), "an input changed"
    load_dotenv(ROOT / ".env")
    os.environ.update(LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false")
    book, gate, held = {"cap_usd": CAP, "calls": [], "not_called": []}, threading.Condition(), [0.0]

    def spent():
        return sum(c["charged_usd"] for c in book["calls"])

    def one(job):
        name, text, k = job
        x = inputs[name, text]
        worst = (size(x) * RATE_IN + BUDGET * RATE_OUT) / 1e6
        with gate:
            while spent() + held[0] + worst > CAP and held[0] > 1e-9:
                gate.wait()
            if spent() + worst > CAP:
                book["not_called"].append(job)
                write(ledger, book)
                return print("cap: not called", job, flush=True)
            held[0] += worst
        rec, answer, error, start = {}, None, None, time.perf_counter()
        try:
            answer = engine.invoke(x["model"], x["effort"], x["budget"], x["output"], x["prompt"], x["payload"], rec)
        except Exception as e:  # noqa: BLE001  (a failed call is a result of this test)
            error = f"{type(e).__name__}: {str(e)[:200]}"
        use = rec.get("usage") or {}
        cost = (use.get("input_tokens", 0) * RATE_IN + use.get("output_tokens", 0) * RATE_OUT) / 1e6 if use else worst
        with gate:
            held[0] -= worst
            book["calls"].append({"case": name, "text": text, "replicate": k, "usage": use, "charged_usd": round(cost, 6), "seconds": round(time.perf_counter() - start, 1), "error": error})
            write(ledger, book)
            write(HERE / "runs" / f"{name}-{text}-{k}.json", {"case": name, "text": text, "replicate": k, "answer": answer, "error": error})
            gate.notify_all()
            print(name, text, k, error or answer["status"], f"USD {cost:.4f}, total {spent():.4f}", flush=True)
    with ThreadPoolExecutor(THREADS) as ex:
        list(ex.map(one, jobs()))


def score():
    rows, out = scored(HERE / "runs")
    book = read(HERE / "llm-ledger.json")
    write(HERE / "results.json", {"summary": out, "calls": len(book["calls"]), "not_called": book["not_called"], "usd": round(sum(c["charged_usd"] for c in book["calls"]), 4), "answers": rows})
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"preflight": preflight, "run": run, "score": score}[sys.argv[1]]()
