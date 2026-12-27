"""One paid run of the complete workflow for Starbucks with the year judgement, retrieval F and the four-category report on.
preflight / freeze: free.   run: the paid run, once.   score [folder]: G1 to G8 of PLAN.zh-TW.md, free.
Cost control, tracing of numbers and the Layer 3 checks are those of the earlier run (v1.2-sbux-second-review-live/run_live.py). Keys are never read here."""
import importlib.util, json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(ROOT / "app")]
def load(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
old = load("earlier_live", EXP / "v1.2-sbux-second-review-live/run_live.py"); read, sha, short, ARGS = old.read, old.sha, old.short, old.ARGS
BEFORE = old.OUT; OUT = HERE / "live-SBUX"; LEDGER = old.LEDGER = HERE / "live-ledger.sqlite"; LOG = HERE / "live-engine.log"; LIMIT = 0.35
SWITCHES = {"S3_SECOND_REVIEW": "on", "S3_RETRIEVAL_F": "on", "S3_REPORT_VIEW": "four", "S3_STATEMENT_FALLBACK": "off"}
KEPT = {"Q_OPM_001": "p0273", "Q_OPI_001": "p0273", "Q_INT_001": "p0292", "Q_OCF_001": "p0327"}
save = lambda name, x: (HERE / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
allowed = lambda r: {short(a["id"]): a["role"] for a in r.get("scope_authorization") or [] if a.get("role")}


def preflight():
    saved = read(BEFORE / "settings.json"); given = dict(zip([a[2:] for a in ARGS[::2]], ARGS[1::2])); git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    check = lambda script: subprocess.run([sys.executable, str(ROOT / script), "--check"], cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    found = {"same_filing_as_the_earlier_run": all(str(saved[k]) == v for k, v in given.items()), "not_run_before": not LEDGER.exists() and not OUT.exists(), "commit": git("rev-parse", "--short", "HEAD"), "engine_and_app_unchanged_since_the_commit": git("status", "--porcelain", "--", "scripts", "app", "src", "tests") == "",
             "engine": check("docs/S3-simplified-mvp/experiments/v1.2-period-retrieval-integration/fingerprint.py"), "app": check("docs/S3-simplified-mvp/release-app-v1/app_freeze.py"), "limit_usd": LIMIT, "switches": SWITCHES, "arguments": ARGS}
    found["ready"] = bool(found["same_filing_as_the_earlier_run"] and found["not_run_before"] and found["engine_and_app_unchanged_since_the_commit"] and found["engine"].endswith("ok") and found["app"].endswith("ok")); return found


def files(): return {"PLAN.zh-TW.md": sha(HERE / "PLAN.zh-TW.md"), "run_live.py": sha(__file__), "earlier run_live.py": sha(old.__file__)}


def run():
    assert read(HERE / "FREEZE.json")["files"] == files(), "plan or script changed after the freeze"; assert preflight()["ready"], "not ready"
    env = {k: v for k, v in os.environ.items() if not k.startswith("S3_")} | SWITCHES | {"PYTHONUTF8": "1"}; start = time.time()
    with LOG.open("w", encoding="utf-8") as log:
        proc = subprocess.Popen([str(old.PY), str(ROOT / "app/s3_ui/live_entry.py"), "--ledger", str(LEDGER), "--limit-usd", repr(LIMIT), "--stage", "sbux-year-and-retrieval", "graph", *ARGS, "--output", str(OUT)], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try: code = proc.wait(timeout=900)
        except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True); code = "timeout"
    save("run-status.json", {"exit_code": code, "seconds": round(time.time() - start, 1), "limit_usd": LIMIT, "switches": SWITCHES, "spent": old.spent()}); print(read(HERE / "run-status.json"))


def score(folder):
    import run_s3_mvp as engine
    folder = Path(folder).resolve(); recs = {p.stem: read(p) for p in sorted(folder.glob("Q_*.json"))}; was = {p.stem: read(p) for p in sorted(BEFORE.glob("Q_*.json"))}; four = folder / "composer/presentation.json"; shown = {q["question_id"]: q for q in read(four)["questions"]}; new = folder == OUT.resolve(); status = read(HERE / "run-status.json") if new else None; g = {}
    if new: g["G1"] = [x for x, bad in (("exit code", status["exit_code"] != 0), ("cost", status["spent"]["usd_at_the_gate_rates"] > LIMIT), ("unknown usage", status["spent"]["not_settled"]), ("report", not (folder / "composer/investigation-report.json").is_file()), ("questions", sorted(recs) != sorted(was)), ("question errors", [q for q, r in recs.items() if r.get("status") != "completed" or r.get("evaluation_error")])) if bad]
    amounts = lambda d: sorted((f["name"], f["period_end"], str(f["value"])) for f in read(d / "structured.json")["validated_facts"]); text = lambda d: [(p["id"], p["text"]) for p in engine.paragraphs((d / "SBUX.html").read_text(encoding="utf-8-sig"), read(d / "structured.json")["filing"])]
    g["G2"] = [x for x, bad in (("paragraphs", text(folder) != text(BEFORE)), ("verified amounts", amounts(folder) != amounts(BEFORE))) if bad]
    g["G3"] = [q for q, r in recs.items() if (allowed(r) and not (r.get("sol") or {}).get("parsed")) or (r.get("sol") and "comparison_period" not in r["sol_input"])]
    rev = recs["Q_REV_001"]; where = {"candidate": next((i for i, c in enumerate(rev["candidates"], 1) if short(c["id"]) == "p0279"), None)}; at = where["candidate"]
    where.update(first_review=[x["role"] for x in rev["mini"]["parsed"]["links"] if x["evidence_index"] == at], second_review=[[c["period_matches"], c["support"], c["basis"], c["reason"]] for c in ((rev.get("sol") or {}).get("parsed") or {}).get("claims", []) if c["index"] == at], authorized=allowed(rev).get("p0279"), excluded_for_the_year=any(short(i) == "p0279" for i in rev.get("prior_period_excluded_evidence") or []), shown=[x["support"] for x in shown["Q_REV_001"]["explanations"] if short(x["id"]) == "p0279"], cause=shown["Q_REV_001"]["cause"])
    g["G4"] = [k for k in ("candidate", "authorized", "shown") if not where[k]]; g["G5"] = ["p0272 authorized"] if "p0272" in allowed(rev) else []
    lost = {q: {"candidate": any(short(c["id"]) == p for c in recs[q]["candidates"]), "first_review": [x["role"] for x in recs[q]["mini"]["parsed"]["links"] if short(recs[q]["candidates"][x["evidence_index"] - 1]["id"]) == p], "second_review": [[c["period_matches"], c["support"], c["reason"]] for c in ((recs[q].get("sol") or {}).get("parsed") or {}).get("claims", []) if short(recs[q]["candidates"][c["index"] - 1]["id"]) == p]} for q, p in KEPT.items() if p not in allowed(recs[q])}; g["G6"] = [f"{q} {KEPT[q]}" for q in lost]
    spec = importlib.util.spec_from_file_location("layer3_checks", EXP / "v1.2-layer3-integration/checks.py"); L3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L3); layer3 = L3.one((str(folder), None)); g["G7"] = layer3.get("failed", [layer3.get("skipped")]); g["G8"] = []; answers = {}
    for q, r in recs.items():
        final = old.final_of(r); quotes = {short(a["id"]): a["quote"] for a in r.get("scope_authorization") or [] if a.get("role")}
        a = answers[q] = {"authorized": allowed(r), "authorized_in_the_earlier_run": allowed(was[q]) if q in was else None, "sol": bool(r.get("sol")), "cause": [shown[q]["cause"], "earlier:", next((x["cause"] for x in read(BEFORE / "composer/presentation.json")["questions"] if x["question_id"] == q), None)], "headings_left_out": [short(i) for i in (r.get("retrieval_f") or {}).get("headings_left_out", [])], "excluded_for_the_year": [short(i) for i in r.get("prior_period_excluded_evidence") or []],
                          "new_quotes": {p: t for p, t in quotes.items() if p not in (allowed(was[q]) if q in was else {})}, "quotes_the_older_year_rule_would_exclude": [p for p, t in quotes.items() if engine.prior_only_disclosure(t, r["fiscal_metadata"])], "sentences": [], "earlier_sentences": [c["claim"] for c in (old.final_of(was[q]) or {}).get("claims", [])] if q in was else None}
        if not final: continue
        evidence = {e["id"]: e["text"] for e in r.get("evidence") or []}; context = {m["metric_id"]: m for m in r["final_input"]["financial_context"]}
        for c in final["claims"]:
            strange = [i for i in c["evidence_ids"] if i not in evidence and i not in context]; related = [json.dumps(m["value"]) for m in context.values() if m["metric_id"] in c["evidence_ids"] or set(m.get("evidence_ids") or []) & set(c["evidence_ids"])]
            missing = old.untraced(c["claim"], [evidence.get(i, "") for i in c["evidence_ids"]] + related); a["sentences"].append({"text": c["claim"], "evidence": [short(i) for i in c["evidence_ids"]], "numbers_not_found": missing})
            if strange or missing: g["G8"].append([q, strange, missing, c["claim"][:120]])
        a["open_questions"] = final.get("open_questions")
    return {"folder": folder.relative_to(EXP).as_posix(), "problems": g, "passed": {k: not v for k, v in g.items()}, "p0279": where, "lost": lost, "layer3_items_checked": sum(layer3.get("checked", {}).values()), "status": status, "answers": answers}


if __name__ == "__main__":
    if sys.argv[1] == "preflight": print(json.dumps(preflight(), indent=1))
    elif sys.argv[1] == "freeze": save("FREEZE.json", {"frozen_before_the_run": True, "files": files(), "preflight": preflight()}); print("frozen", read(HERE / "FREEZE.json")["preflight"]["ready"])
    elif sys.argv[1] == "run": run()
    elif sys.argv[1] == "score": result = score(sys.argv[2] if len(sys.argv) > 2 else OUT); (len(sys.argv) > 2) or save("results.json", result); print(json.dumps(result, ensure_ascii=False, indent=1))
