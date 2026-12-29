"""Second test on three companies nobody has looked at. The program of the first test does the work (../v1.2-three-company-test/run_test.py);
this file only changes the folder and the frozen version and adds the measures. Rules: PLAN.zh-TW.md.
  order | prepare | passages <TICKER> <QUESTION> | freeze | score    as in the first test, free
  fixes     free, network: the companies of BC-66, BC-95 and BC-96 with real downloads, no model   -> fix-check.json
  run       PAID, only after approval: one run per company, each with its own ledger and cap
  metrics   free: the measures defined in the plan                                                   -> metrics.json"""
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent / "v1.2-three-company-test"
spec = importlib.util.spec_from_file_location("first_test", FIRST / "run_test.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
T.HERE, T.LOG, T.__file__ = HERE, HERE / "engine.log", str(Path(__file__).resolve())
ENGINE = "docs/S3-simplified-mvp/experiments/v1.2-new-company-fixes/fingerprint.py"
APP = "docs/S3-simplified-mvp/release-app-v1/app_freeze.py"


def order():
    """The committed order of the first test, from the first company that was not looked at."""
    old, seen = T.read(FIRST / "draw.json"), [r["ticker"] for r in T.read(FIRST / "prepared.json")]
    assert [c["ticker"] for c in old["order"][:len(seen)]] == seen
    left = old["order"][len(seen):]
    assert not {c["ticker"] for c in left} & set(T.HELD_OUT) and not {c["cik"] for c in left} & set(T.HELD_OUT.values())
    T.save("draw.json", {"from": "../v1.2-three-company-test/draw.json", "sha256": T.sha(FIRST / "draw.json"), "looked_at_before": seen, "order": left})
    print([c["ticker"] for c in left])


def prompts():
    """Everything the models are told that does not depend on the company, and the models themselves."""
    import run_s3_mvp as engine
    from s3_components import evaluator_schema, final_rules, measure_check
    text = {"first_model": evaluator_schema.PROMPT, "second_model": engine.semantic.prompt, "answer": final_rules.RULES, "requirement": measure_check.REQUIREMENT, "names_in_the_requirement": json.dumps(measure_check.IN_WORDS, sort_keys=True)}
    return {"sha256": {k: hashlib.sha256(v.encode()).hexdigest() for k, v in text.items()}, "models": {"first": engine.LUNA if hasattr(engine, "LUNA") else "gpt-6-luna", "second": engine.SOL}}


def ready():
    def check(script):
        return subprocess.run([sys.executable, str(T.ROOT / script), "--check"], cwd=T.ROOT, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    three, answers = [r for r in T.read(HERE / "prepared.json") if "skipped" not in r], T.read(HERE / "answers.json")
    found = {"commit": T.git("rev-parse", "--short", "HEAD"), "engine_and_app_unchanged_since_the_commit": T.git("status", "--porcelain", "--", "scripts", "app", "src") == "",
             "engine": check(ENGINE), "app": check(APP), "prompts_and_models": prompts(), "first_program": T.sha(FIRST / "run_test.py"), "companies": [r["ticker"] for r in three],
             "every_question_answered_before": all(q in answers[r["ticker"]]["questions"] for r in three for q in r["with_a_reason"]),
             "figures_checked_before": all(set(r["figures"]) == set(answers[r["ticker"]]["figures"]) for r in three),
             "cap_usd_per_company": T.CAP, "cap_usd_total": T.CAP * T.COMPANIES, "switches": T.SWITCHES}
    found["ready"] = len(three) == T.COMPANIES and all(found[k].endswith("ok") for k in ("engine", "app")) and all(found[k] for k in ("engine_and_app_unchanged_since_the_commit", "every_question_answered_before", "figures_checked_before"))
    return found


T.ready = ready


def fixes():
    """Real downloads for the companies the corrections were made for. Kept apart from the test."""
    T.HERE, rows = HERE / "fix-check", []
    (HERE / "fix-check/prepared").mkdir(parents=True, exist_ok=True)
    first = {c["ticker"]: c["cik"] for c in T.read(FIRST / "draw.json")["order"]}
    for ticker, cik in {"HLT": first["HLT"], "NOC": 1133421, "HAS": first["HAS"], "SNPS": first["SNPS"]}.items():
        done = subprocess.run([sys.executable, __file__, "fix_one", ticker, str(cik)], capture_output=True, text=True, encoding="utf-8")
        row = json.loads(done.stdout.strip().splitlines()[-1]) if done.returncode == 0 else {"ticker": ticker, "stopped": (done.stderr.strip().splitlines() or ["?"])[-1][:300]}
        rows.append({**{k: v for k, v in row.items() if k not in ("arguments",)}, "downloads": downloads(HERE / "fix-check/prepared" / ticker)})
        print(ticker, row.get("stopped") or f"{len(row['figures'])} figures, {row['questions']}", rows[-1]["downloads"], flush=True)
    T.HERE = HERE
    T.save("fix-check.json", rows)


def downloads(folder):
    path = folder / "download.json"
    return {k: {x: v.get(x) for x in ("attempts", "seconds", "error") if v.get(x) is not None} for k, v in T.read(path).items()} if path.is_file() else {}


def wrong_and_right(questions, company):
    for q, r in questions.items():
        good, bad = r["right_and_accepted"], list(r["accepted_but_not_in_the_answers"])
        yield {"company": company, "question": q, "right_in_the_filing": len(good) + len(r["right_but_missed"]), "right_accepted": len(good), "wrong_accepted": len(bad)}


def metrics(folder=HERE):
    """The measures of the plan, always with numerator and denominator."""
    folder = Path(folder)
    results, status, looked = T.read(folder / "results.json")["companies"], T.read(folder / "run-status.json")["runs"], T.read(folder / "prepared.json")
    rows = [x for t, d in results.items() for x in wrong_and_right(d["questions"], t)]
    quotes, claims = [0, 0], [0, 0]
    for t, d in results.items():
        for path in sorted((folder / "runs" / f"live-{t}").glob("Q_*.json")):
            r = T.read(path)
            quotes[1] += sum(bool(a.get("role")) for a in r.get("scope_authorization") or [])
            claims[1] += len((T.old.final_of(r) or {}).get("claims", []))
        quotes[0] -= len(d["quotes_not_in_the_filing"])
        claims[0] -= len(d["numbers_without_a_source"])
    quotes[0] += quotes[1]
    claims[0] += claims[1]

    def total(key, some=rows):
        return sum(r[key] for r in some)
    has, none = [r for r in rows if r["right_in_the_filing"]], [r for r in rows if not r["right_in_the_filing"]]
    answered = [r for r in rows if r["right_accepted"] + r["wrong_accepted"]]
    figures = sum(d["figures"] for d in results.values())
    accepted = total("right_accepted") + total("wrong_accepted")
    counts = {
        "companies prepared / looked at": [sum(not str(r.get("skipped", "")).startswith("the engine") for r in looked), len(looked)],
        "companies used in the test / looked at": [sum("skipped" not in r for r in looked), len(looked)],
        "figures right / shown": [figures - sum(len(d["wrong_figures"]) for d in results.values()), figures],
        "evidence precision": [total("right_accepted"), accepted],
        "evidence recall": [total("right_accepted"), total("right_in_the_filing")],
        "question precision": [sum(not r["wrong_accepted"] for r in answered), len(answered)],
        "question recall": [sum(bool(r["right_accepted"]) and not r["wrong_accepted"] for r in has), len(has)],
        "correctly left open": [sum(not r["wrong_accepted"] for r in none), len(none)],
        "quotes word for word in the filing": quotes,
        "sentences whose numbers have a source": claims}
    out = {"measures": {k: {"count": f"{a} / {b}", "value": round(a / b, 3) if b else None} for k, (a, b) in counts.items()},
           "cost_and_time": {r["ticker"]: {"usd": r["spent"]["usd_at_the_gate_rates"], "seconds": r["seconds"], "exit_code": r["exit_code"]} for r in status}, "questions": rows}
    if folder == HERE:
        T.save("metrics.json", out)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    command, rest = sys.argv[1], sys.argv[2:]
    if command == "prepare_one":
        row = T.prepare_one(rest[0], int(rest[1]))
        print(json.dumps({**row, "downloads": downloads(HERE / "prepared" / rest[0])}, default=str))
    elif command == "fix_one":
        T.HERE = HERE / "fix-check"
        print(json.dumps(T.prepare_one(rest[0], int(rest[1])), default=str))
    else:
        {"order": order, "fixes": fixes, "metrics": metrics, "prepare": T.prepare, "passages": T.passages, "freeze": T.freeze, "run": T.run, "score": T.score}[command](*rest)
