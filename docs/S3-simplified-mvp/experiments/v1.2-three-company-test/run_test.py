"""Three companies nobody has looked at, one paid run each, before the new version goes online. Rules and limits: PLAN.zh-TW.md.
  draw      network, free: the list of companies in the order fixed by the commit                   -> draw.json
  prepare   network, free: filings of the first companies, no model; which questions are selected   -> prepared/, prepared.json
  passages <TICKER> <QUESTION>   free: the management discussion, to write the answers before the run
  freeze    free: answers, plan and program are fixed                                               -> FREEZE.json
  run       PAID, only after approval: one run per company, each with its own ledger and cap          -> runs/, run-status.json
  score     free: what was accepted, against the answers written before                             -> results.json"""
import hashlib, importlib.util, json, os, re, subprocess, sys, time
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(ROOT / "app")]
CAP, COMPANIES, LOG = 0.50, 3, HERE / "engine.log"  # USD per company; 3 x 0.50 = the approved total of USD 1.50
ledger = lambda ticker: HERE / f"ledger-{ticker}.sqlite"
SWITCHES = {"S3_STATEMENT_FALLBACK": "on", "S3_REPORT_VIEW": "four", "S3_SECOND_REVIEW": "on", "S3_RETRIEVAL_F": "on", "S3_MEASURE_CHECK": "on", "S3_LUNA": "on"}
HELD_OUT = {"GOOGL": 1652044, "NCLH": 1513761, "CASY": 726958, "CVX": 93410, "DVA": 927066, "FIX": 1035983, "FSLR": 1274494, "STLD": 1022671, "NEE": 753308}
LIST = "https://en.wikipedia.org/w/index.php?title=List_of_S%26P_500_companies&oldid=1390039731&action=raw"  # the version used for the earlier draw
def load(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load("earlier_live", EXP / "v1.2-sbux-second-review-live/run_live.py"); read, sha, short = old.read, old.sha, old.short
save = lambda name, x: (HERE / name).write_text(json.dumps(x, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n"); git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
order = lambda seed, cik: hashlib.sha256(f"{seed}|{cik}".encode()).hexdigest()
seed = lambda: git("log", "--diff-filter=A", "--format=%H", "--", (HERE / "PLAN.zh-TW.md").relative_to(ROOT).as_posix()).splitlines()[-1]  # the commit that first contains the plan


def get(url, agent):
    with urlopen(Request(url, headers={"User-Agent": agent}), timeout=60) as r: return r.read()


def companies(text):
    """Rows of the table of members: ticker, name, sector, CIK."""
    out = []
    for row in text.split("\n|-")[1:]:
        cells = [re.sub(r"\{\{[^{}|]*\|([^{}|]*)[^{}]*\}\}", r"\1", re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", c)).strip() for c in re.split(r"\n\|\|?|\|\|", row.strip().lstrip("|"))]; cik = next((c for c in cells if re.fullmatch(r"0\d{9}", c)), None)
        if cik: out.append({"ticker": cells[0], "name": cells[1], "sector": cells[2], "cik": int(cik)})
    return list({c["cik"]: c for c in reversed(out)}.values())[::-1]


def used():
    """Every company number that occurs in a file of the project: SEC addresses and saved settings."""
    seen = set()
    for base in ("docs", "app", "tests", "var", "scripts", "src"):
        for p in (ROOT / base).rglob("*"):
            if p.suffix not in (".json", ".md", ".py", ".csv", ".txt", ".yml") or HERE in p.parents or "__pycache__" in p.parts or not p.is_file() or p.stat().st_size > 60e6: continue
            text = p.read_text(encoding="utf-8", errors="ignore"); seen |= {int(x) for x in re.findall(r"(?:/data/|CIK0*|\"cik(?:_str)?\": ?\"?0*)(\d{2,10})\b", text)}
    return seen


def draw():
    assert git("status", "--porcelain", "--", "scripts", "app", "src", HERE.relative_to(ROOT).as_posix()) == "", "commit first: the commit fixes the order"
    raw = get(LIST, "Mozilla/5.0 (research script)").decode("utf-8"); every = companies(raw); assert len(every) > 480, len(every); known = used() | set(HELD_OUT.values()); s = seed()
    left = sorted((c for c in every if c["sector"] not in ("Financials", "Real Estate") and c["cik"] not in known), key=lambda c: order(s, c["cik"])); assert not {c["ticker"] for c in left} & set(HELD_OUT)
    save("draw.json", {"seed": s, "list": LIST, "list_sha256": hashlib.sha256(raw.encode()).hexdigest(), "members": len(every), "left_after_the_exclusions": len(left), "order": left[:30]}); print(len(every), "members,", len(left), "left:", [c["ticker"] for c in left[:12]])


def prepare_one(ticker, cik):
    """The engine's own first half: download, statements, signals, question selection. No model."""
    os.environ.update(SWITCHES, OPENAI_API_KEY="disabled"); from dotenv import load_dotenv; load_dotenv(ROOT / ".env")
    import run_s3_mvp as engine, run_s3_one_click as one
    def blocked(*a, **k): raise RuntimeError("model calls are disabled here")
    engine.OpenAI = engine.ChatOpenAI = engine.embed = blocked; agent = os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT"); found, (now, before) = one.find_filings(ticker, agent); assert found == cik, "another company"
    args = ["--ticker", ticker, "--cik", str(cik), "--accession", now["accessionNumber"], "--stem", now["primaryDocument"][:-4], "--filed", now["filingDate"], "--current", now["reportDate"], "--prior", before["reportDate"]]
    ctx = engine.company_context(engine.parse_arguments([*args, "--output", str(HERE / "prepared" / ticker)]))
    for step in (engine.company_acquisition, engine.company_validation, engine.company_screening, engine.company_selection): step(ctx)
    from s3_components import measure_check as M
    return {"ticker": ticker, "arguments": args, "questions": ctx.args.questions, "with_a_reason": [q for q in ctx.args.questions if q in M.ASKED], "figures": {f"{f['name']} {f['period_end']}": str(f["value"]) for f in ctx.company["validated_facts"]}, "fiscal_years": {k: [ctx.args.fiscal_metadata[k]["fiscal_year"], ctx.args.fiscal_metadata[k]["status"]] for k in ("target", "prior")}, "filing_sha256": hashlib.sha256((HERE / "prepared" / ticker / f"{ticker}.html").read_bytes()).hexdigest()}


def prepare():
    """In the drawn order. A company is only skipped for a reason that is known before any model is called."""
    rows = []
    for c in read(HERE / "draw.json")["order"]:
        done = subprocess.run([sys.executable, __file__, "prepare_one", c["ticker"], str(c["cik"])], capture_output=True, text=True, encoding="utf-8"); lines = done.stdout.strip().splitlines()
        row = json.loads(lines[-1]) if done.returncode == 0 else {"ticker": c["ticker"], "skipped": "the engine cannot prepare this filing: " + (done.stderr.strip().splitlines() or ["?"])[-1][:300]}
        if "skipped" not in row and any(y[1] != "verified" for y in row["fiscal_years"].values()): row["skipped"] = "fiscal years not verified"
        if "skipped" not in row and len(row["with_a_reason"]) < 2: row["skipped"] = "fewer than two questions that ask for a reason"
        rows.append({"name": c["name"], "sector": c["sector"], **row}); print(row["ticker"], row.get("skipped") or row["questions"], flush=True)
        if sum("skipped" not in r for r in rows) == COMPANIES: break
    save("prepared.json", rows)


def passages(ticker, qid):
    import run_s3_mvp as engine
    d = HERE / "prepared" / ticker; docs = engine.paragraphs((d / f"{ticker}.html").read_text(encoding="utf-8-sig"), read(d / "structured.json")["filing"]); from s3_components import measure_check as M; found = [p for p, m in M.PHRASES if m == M.ASKED[qid]]
    for x in docs:
        if any(p in M.words(x["text"]) for p in found) and re.search(r"item 7\b|management.s discussion", " ".join(x["section_path"]), re.I): print(short(x["id"]), " > ".join(x["section_path"][1:])[:120], "\n  ", x["text"][:1500])


def spent(ticker): old.LEDGER = ledger(ticker); return old.spent()
def files(): return {n: sha(HERE / n) for n in ("PLAN.zh-TW.md", "run_test.py", "draw.json", "prepared.json", "answers.json")}
def ready():
    check = lambda s: subprocess.run([sys.executable, str(ROOT / s), "--check"], cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()[-1]; three = [r for r in read(HERE / "prepared.json") if "skipped" not in r]; answers = read(HERE / "answers.json")
    found = {"commit": git("rev-parse", "--short", "HEAD"), "engine_and_app_unchanged_since_the_commit": git("status", "--porcelain", "--", "scripts", "app", "src") == "", "engine": check("docs/S3-simplified-mvp/experiments/v1.2-measure-check/fingerprint.py"), "app": check("docs/S3-simplified-mvp/release-app-v1/app_freeze.py"), "companies": [r["ticker"] for r in three], "every_question_answered_before": all(q in answers[r["ticker"]]["questions"] for r in three for q in r["with_a_reason"]), "figures_checked_before": all(set(r["figures"]) == set(answers[r["ticker"]]["figures"]) for r in three), "cap_usd_per_company": CAP, "cap_usd_total": CAP * COMPANIES, "switches": SWITCHES}
    found["ready"] = len(three) == COMPANIES and found["engine_and_app_unchanged_since_the_commit"] and found["engine"].endswith("ok") and found["app"].endswith("ok") and found["every_question_answered_before"] and found["figures_checked_before"]; return found
def freeze(): r = ready(); save("FREEZE.json", {"frozen_before_the_run": True, "files": files(), "preflight": r}); print(json.dumps(r, indent=1))


def run():
    assert read(HERE / "FREEZE.json")["files"] == files(), "changed after the freeze"; assert ready()["ready"] and not list(HERE.glob("ledger-*.sqlite")) and not (HERE / "runs").exists(), "not ready, or already run"
    env = {k: v for k, v in os.environ.items() if not k.startswith("S3_")} | SWITCHES | {"PYTHONUTF8": "1"}; rows = []
    for r in (x for x in read(HERE / "prepared.json") if "skipped" not in x):
        start = time.time()
        with LOG.open("a", encoding="utf-8") as log:
            proc = subprocess.Popen([str(old.PY), str(ROOT / "app/s3_ui/live_entry.py"), "--ledger", str(ledger(r["ticker"])), "--limit-usd", repr(CAP), "--stage", f"three-{r['ticker']}", "graph", *r["arguments"], "--output", str(HERE / "runs" / f"live-{r['ticker']}")], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            try: code = proc.wait(timeout=900)
            except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True); code = "timeout"
        rows.append({"ticker": r["ticker"], "exit_code": code, "seconds": round(time.time() - start, 1), "spent": spent(r["ticker"])}); save("run-status.json", {"cap_usd_per_company": CAP, "switches": SWITCHES, "runs": rows}); print(r["ticker"], code, rows[-1]["seconds"], rows[-1]["spent"]["usd_at_the_gate_rates"], flush=True)


def score_one(folder, expected):
    """One finished run against the answers written before it. Also used on a saved development run to test this program."""
    folder = Path(folder); shown = {q["question_id"]: q for q in read(folder / "composer/presentation.json")["questions"]}; out = {"questions": {}, "wrong_figures": [], "numbers_without_a_source": [], "accepted_without_the_second_model": [], "quotes_not_in_the_filing": [], "first_model_was_not_luna": []}
    got = {f"{f['name']} {f['period_end']}": str(f["value"]) for f in read(folder / "structured.json")["validated_facts"]}; out["wrong_figures"] = [k for k, v in got.items() if expected["figures"].get(k) is None or Decimal(v) != Decimal(expected["figures"][k])]; out["figures"] = len(got)
    for path in sorted(folder.glob("Q_*.json")):
        q, r = path.stem, read(path); text = {c["id"]: c["text"] for c in r.get("candidates") or []}; rows = [a for a in r.get("scope_authorization") or [] if a.get("role")]; accepted = {short(a["id"]): a for a in rows}; final = old.final_of(r)
        if (r.get("mini") or r.get("final")) and r.get("first_model") != "gpt-6-luna": out["first_model_was_not_luna"].append(q)
        if rows and not (r.get("sol") or {}).get("parsed"): out["accepted_without_the_second_model"].append(q)
        out["quotes_not_in_the_filing"] += [f"{q} {short(a['id'])}" for a in rows if a["quote"] not in text.get(a["id"], "")]
        if final:
            evidence = {e["id"]: e["text"] for e in r.get("evidence") or []}; context = {m["metric_id"]: m for m in r["final_input"]["financial_context"]}
            for c in final["claims"]:
                near = [json.dumps(m["value"]) for m in context.values() if m["metric_id"] in c["evidence_ids"] or set(m.get("evidence_ids") or []) & set(c["evidence_ids"])]; missing = old.untraced(c["claim"], [evidence.get(i, "") for i in c["evidence_ids"]] + near)
                if missing: out["numbers_without_a_source"].append([q, missing, c["claim"][:160]])
        if q not in expected["questions"]: continue
        want = expected["questions"][q]; said = {short(r["candidates"][c["index"] - 1]["id"]): c for c in ((r.get("sol") or {}).get("parsed") or {}).get("claims", []) if 0 < c["index"] <= len(r["candidates"])}
        out["questions"][q] = {"status": r.get("status"), "error": r.get("evaluation_error"), "cause_shown": shown[q]["cause"], "right_and_accepted": sorted(set(accepted) & set(want["right"])), "right_but_missed": {p: {"among_the_15": any(i.endswith(p) for i in text), "second_model": [said[p]["support"], said[p]["basis"]] if p in said else None, "rules": next((a["reason"] for a in r.get("scope_authorization") or [] if a["id"].endswith(p)), None)} for p in want["right"] if p not in accepted},
                               "accepted_but_not_in_the_answers": {p: {"quote": a["quote"], "named": (a.get("named_measure_check") or {}).get("named"), "role": a["role"]} for p, a in accepted.items() if p not in want["right"]}, "sentences": [c["claim"] for c in (final or {}).get("claims", [])]}
    return out


def score():
    answers, status = read(HERE / "answers.json"), read(HERE / "run-status.json"); done = {r["ticker"]: score_one(HERE / "runs" / f"live-{r['ticker']}", answers[r["ticker"]]) for r in status["runs"] if (HERE / "runs" / f"live-{r['ticker']}" / "composer/presentation.json").is_file()}; every = [q for d in done.values() for q in d["questions"].values()]
    out = {"runs_finished": f"{sum(r['exit_code'] == 0 for r in status['runs'])} of {COMPANIES}", "usd": round(sum(r["spent"]["usd_at_the_gate_rates"] for r in status["runs"]), 6), "cap_usd": CAP * COMPANIES, "highest_need_of_one_company_usd": max(r["spent"]["highest_need_usd"] for r in status["runs"]), "figures": sum(d["figures"] for d in done.values()), "wrong_figures": sum(len(d["wrong_figures"]) for d in done.values()), "questions_with_a_reason": len(every), "right_accepted": sum(len(q["right_and_accepted"]) for q in every), "right_missed": sum(len(q["right_but_missed"]) for q in every), "accepted_but_not_in_the_answers": sum(len(q["accepted_but_not_in_the_answers"]) for q in every),
           "program_checks": {k: sum(len(d[k]) for d in done.values()) for k in ("numbers_without_a_source", "accepted_without_the_second_model", "quotes_not_in_the_filing", "first_model_was_not_luna")}, "question_errors": [q["error"] for q in every if q["error"]]}
    save("results.json", {"summary": out, "companies": done}); print(json.dumps({"summary": out, "companies": done}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "prepare_one": print(json.dumps(prepare_one(sys.argv[2], int(sys.argv[3])), default=str))
    else: {"draw": draw, "prepare": prepare, "passages": passages, "freeze": freeze, "run": run, "score": score}[sys.argv[1]](*sys.argv[2:])
