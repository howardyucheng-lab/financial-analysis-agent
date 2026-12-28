"""One paid run of the complete workflow for Starbucks with the net margin requirement of BC-88, step 2 (second review, retrieval F, four-category report on).
preflight / freeze: free.   run: the paid run, once.   score [folder]: G1 to G8 and N1 to N3 of PLAN.zh-TW.md, free.
G1 to G8 are computed by the script of the run before (v1.2-sbux-year-and-retrieval-live/run_live.py), with that run as the comparison. Keys are never read here."""
import importlib.util, json, os, subprocess, sys, time  # noqa: E401
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]
spec = importlib.util.spec_from_file_location("last_live", EXP / "v1.2-sbux-year-and-retrieval-live/run_live.py"); last = importlib.util.module_from_spec(spec); spec.loader.exec_module(last)
old, read, sha, short, ARGS = last.old, last.read, last.sha, last.short, last.ARGS; BEFORE = last.OUT; OUT = HERE / "live-SBUX"; LEDGER = HERE / "live-ledger.sqlite"; LOG = HERE / "live-engine.log"; LIMIT = 0.35; SWITCHES = last.SWITCHES
last.HERE, last.OUT, last.BEFORE, last.LEDGER, old.LEDGER = HERE, OUT, BEFORE, LEDGER, LEDGER; QID = "Q_NPM_001"
save = lambda name, x: (HERE / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")  # noqa: E731


def preflight():
    saved = read(BEFORE / "settings.json"); given = dict(zip([a[2:] for a in ARGS[::2]], ARGS[1::2])); git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    check = lambda script: subprocess.run([sys.executable, str(ROOT / script), "--check"], cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()[-1]  # noqa: E731
    found = {"same_filing_as_the_earlier_run": all(str(saved[k]) == v for k, v in given.items()), "not_run_before": not LEDGER.exists() and not OUT.exists(), "commit": git("rev-parse", "--short", "HEAD"), "engine_and_app_unchanged_since_the_commit": git("status", "--porcelain", "--", "scripts", "app", "src", "tests") == "",
             "engine": check("docs/S3-simplified-mvp/experiments/v1.2-net-margin-requirement/fingerprint.py"), "app": check("docs/S3-simplified-mvp/release-app-v1/app_freeze.py"), "limit_usd": LIMIT, "switches": SWITCHES, "arguments": ARGS}
    found["ready"] = bool(found["same_filing_as_the_earlier_run"] and found["not_run_before"] and found["engine_and_app_unchanged_since_the_commit"] and found["engine"] == "tree af90c73670fc ok" and found["app"].endswith("ok")); return found


def files(): return {"PLAN.zh-TW.md": sha(HERE / "PLAN.zh-TW.md"), "run_live.py": sha(__file__), "run_live.py of the run before": sha(last.__file__), "run_live.py of the first run": sha(old.__file__)}


def run():
    assert read(HERE / "FREEZE.json")["files"] == files(), "plan or script changed after the freeze"; assert preflight()["ready"], "not ready"
    env = {k: v for k, v in os.environ.items() if not k.startswith("S3_")} | SWITCHES | {"PYTHONUTF8": "1"}; start = time.time()
    with LOG.open("w", encoding="utf-8") as log:
        proc = subprocess.Popen([str(old.PY), str(ROOT / "app/s3_ui/live_entry.py"), "--ledger", str(LEDGER), "--limit-usd", repr(LIMIT), "--stage", "sbux-net-margin", "graph", *ARGS, "--output", str(OUT)], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try: code = proc.wait(timeout=900)
        except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True); code = "timeout"
    save("run-status.json", {"exit_code": code, "seconds": round(time.time() - start, 1), "limit_usd": LIMIT, "switches": SWITCHES, "spent": old.spent()}); print(read(HERE / "run-status.json"))


def score(folder):
    import run_s3_mvp as engine, s3_presentation as P  # noqa: E401
    folder = Path(folder).resolve(); build = P.build
    def without_effects(*a, **k):
        data = build(*a, **k); [q.update(calculations=[c for c in q["calculations"] if c.get("kind") != "effects"]) for q in data["questions"]]; return data
    P.build = without_effects      # G7: the Layer 3 checks are older than the net margin effects and do not know them; N3 checks the effects
    try: result = last.score(folder)
    finally: P.build = build
    new = engine.DIRECT_REQUIREMENT[QID]; r = read(folder / f"{QID}.json"); q, = [x for x in read(folder / "composer/presentation.json")["questions"] if x["question_id"] == QID]; first, = [x for x in read(folder / "composer/investigation-report.json")["questions"] if x["question_id"] == QID]
    text = lambda rows: next(x["description"] for x in rows if x["requirement_id"] == "R2"); related = {x["subject"]: [x["state"], [short(e["id"]) for e in x["explanations"]]] for x in q.get("related_explanations") or []}; effects = [[[row["effect"] for row in c["rows"]], c["total"]] for c in q["calculations"] if c.get("kind") == "effects"]; g = result["problems"]  # noqa: E731
    g["N1"] = [k for k, v in (("first review", text(r["mini_input"]["required_evidence"])), ("register", text(r["registry"]["requirements"]))) if v != new]
    g["N2"] = [x for x, bad in (("authorized", last.allowed(r)), ("final answer", old.final_of(r)), ("claims", r["claims"]), ("status of the original report", first["display_status"] != "Insufficient Evidence"), ("explanations in the original report", first["authorized_explanations"])) if bad]
    g["N3"] = [x for x, bad in (("reason", q["cause"] != "not_identified"), ("explanations", q["explanations"]), ("effects", effects != [[["−5.12", "−0.28"], "−5.40"]]), ("operating margin", related.get("operating margin", [None])[0] != "explained"), ("revenue", related.get("revenue", [None])[0] != "explained")) if bad]
    result["passed"] = {k: not v for k, v in g.items()}; links = lambda x: [[x["candidates"][k["evidence_index"] - 1]["id"].split("-")[-1], k["role"]] for k in ((x.get("mini") or {}).get("parsed") or {}).get("links", [])]  # noqa: E731
    result["net_margin"] = {"first_review": [(x["status"], x["reason"]) for x in ((r.get("mini") or {}).get("parsed") or {}).get("requirement_evaluations", [])], "first_review_links": links(r), "second_review": (r.get("sol") or {}).get("parsed"), "routing": r.get("routing"), "original_report": first["display_status"], "reason": q["cause"], "effects": effects, "related": related, "open_points": [[short(x["id"]), x.get("reason")] for x in q["gaps"] if x.get("id")]}
    was = {p.stem: read(p) for p in BEFORE.glob("Q_*.json")}; result["compared_with_the_run_before"] = {k: {"first_review_input_is_the_same": v.get("mini_input") == was[k].get("mini_input"), "first_review_links": [links(v), "before:", links(was[k])], "authorized": [last.allowed(v), "before:", last.allowed(was[k])]} for k in sorted(was) for v in [read(folder / f"{k}.json")]}
    return result


if __name__ == "__main__":
    if sys.argv[1] == "preflight": print(json.dumps(preflight(), indent=1))
    elif sys.argv[1] == "freeze": save("FREEZE.json", {"frozen_before_the_run": True, "files": files(), "preflight": preflight()}); print("frozen", read(HERE / "FREEZE.json")["preflight"]["ready"])
    elif sys.argv[1] == "run": run()
    elif sys.argv[1] == "score": result = score(sys.argv[2] if len(sys.argv) > 2 else OUT); (len(sys.argv) > 2) or save("results.json", result); print(json.dumps(result, ensure_ascii=False, indent=1))
