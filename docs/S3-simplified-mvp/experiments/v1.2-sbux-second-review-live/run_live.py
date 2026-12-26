"""One paid run of the complete workflow for Starbucks with the second review and the four-category report on.
preflight: checks only, free.   run: the paid run, once.   score [folder]: G1 to G7 of PLAN.zh-TW.md, free.
The spending gate is the one of the Live Workbench (app/s3_ui/live_entry.py), with this run's own limit and ledger. Keys are never read here."""
import hashlib, importlib.util, json, os, re, sqlite3, subprocess, sys, time
from decimal import Decimal as D
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; OUT = HERE / "live-SBUX"; LEDGER = HERE / "live-ledger.sqlite"; LOG = HERE / "live-engine.log"
LIMIT = 0.27; SAVED = EXP / "demo-sbux/live-SBUX"; PY = ROOT / ".venv-app/Scripts/python.exe"
ARGS = ["--ticker", "SBUX", "--cik", "829224", "--accession", "0000829224-25-000114", "--stem", "sbux-20250928", "--filed", "2025-11-14", "--current", "2025-09-28", "--prior", "2024-09-29"]
SWITCHES = {"S3_SECOND_REVIEW": "on", "S3_REPORT_VIEW": "four"}
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8")); sha = lambda p: hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest(); short = lambda i: i.split("-")[-1]
save = lambda name, x: (HERE / name).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def preflight():
    saved = read(SAVED / "settings.json"); given = dict(zip([a[2:] for a in ARGS[::2]], ARGS[1::2])); git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    check = lambda script: subprocess.run([sys.executable, str(ROOT / script), "--check"], cwd=ROOT, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    found = {"same_filing_as_the_saved_run": all(str(saved[k]) == v for k, v in given.items()), "not_run_before": not LEDGER.exists() and not OUT.exists(), "commit": git("rev-parse", "--short", "HEAD"),
             "engine_and_app_unchanged_since_the_commit": git("status", "--porcelain", "--", "scripts", "app", "src", "tests") == "", "engine": check(EXP.relative_to(ROOT) / "v1.2-layer2-integration/fingerprint.py"), "app": check("docs/S3-simplified-mvp/release-app-v1/app_freeze.py"), "limit_usd": LIMIT, "switches": SWITCHES, "arguments": ARGS}
    found["ready"] = bool(found["same_filing_as_the_saved_run"] and found["not_run_before"] and found["engine_and_app_unchanged_since_the_commit"] and found["engine"].endswith("ok") and found["app"].endswith("ok"))
    return found


def run():
    frozen = read(HERE / "FREEZE.json"); assert all(sha(HERE / f) == h for f, h in frozen["files"].items()), "plan or script changed after the freeze"
    assert preflight()["ready"], "not ready"
    env = {k: v for k, v in os.environ.items() if not k.startswith("S3_")} | SWITCHES | {"PYTHONUTF8": "1"}; start = time.time()
    with LOG.open("w", encoding="utf-8") as log:
        proc = subprocess.Popen([str(PY), str(ROOT / "app/s3_ui/live_entry.py"), "--ledger", str(LEDGER), "--limit-usd", repr(LIMIT), "--stage", "sbux-second-review", "graph", *ARGS, "--output", str(OUT)], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try: code = proc.wait(timeout=900)
        except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True); code = "timeout"
    save("run-status.json", {"exit_code": code, "seconds": round(time.time() - start, 1), "limit_usd": LIMIT, "switches": SWITCHES, "spent": spent()}); print(read(HERE / "run-status.json"))


def spent():
    with sqlite3.connect(LEDGER) as db: rows = db.execute("SELECT model,reserved,charged,status,usage FROM calls ORDER BY id").fetchall()
    by = {}
    for model, _, charged, _, _ in rows: x = by.setdefault(model, {"calls": 0, "usd": 0}); x["calls"] += 1; x["usd"] = round(x["usd"] + (charged or 0) / 1e9, 6)
    total, need = 0, 0
    for _, reserved, charged, _, _ in rows: need = max(need, total + reserved); total += charged if charged is not None else reserved
    return {"calls": len(rows), "usd_at_the_gate_rates": round(total / 1e9, 6), "highest_need_usd": round(need / 1e9, 6), "not_settled": sum(r[3] != "settled" for r in rows), "by_model": by}


def final_of(rec): f = rec.get("final") or {}; return f.get("parsed") or (json.loads(f["raw"]) if f.get("raw") else None)


def untraced(sentence, texts):
    """Numbers of a sentence that are not in the cited evidence, allowing the rounding that the sentence shows. Years are skipped."""
    have = [D(x.replace(",", "")) for t in texts for x in re.findall(r"\d[\d,]*(?:\.\d+)?", t) if x.strip(",")]; have += [v * k for v in have for k in (D(10) ** 6, D(10) ** 9)]; out = []
    for text, unit in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*(billion|million)?", sentence):
        text = text.strip(","); v = D(text.replace(",", ""))
        if re.fullmatch(r"20[12]\d", text) and not unit: continue
        k = {"billion": D(10) ** 9, "million": D(10) ** 6}.get(unit, D(1)); step = D(1).scaleb(-len(text.partition(".")[2]))
        if not any(abs(x / k - v) <= step / 2 for x in have): out.append(f"{text} {unit}".strip())
    return out


def score(folder):
    folder = Path(folder).resolve(); sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(ROOT / "app")]; spec = importlib.util.spec_from_file_location("layer3_checks", EXP / "v1.2-layer3-integration/checks.py"); L3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L3)
    recs = {p.stem: read(p) for p in sorted(folder.glob("Q_*.json"))}; old = {p.stem: read(p) for p in sorted(SAVED.glob("Q_*.json"))}; four = folder / "composer/presentation.json"; new = folder == OUT.resolve(); status = read(HERE / "run-status.json") if new else None
    if not four.is_file(): import s3_presentation as P; shown = P.build(folder)
    else: shown = read(four)
    shown = {q["question_id"]: q for q in shown["questions"]}; g = {}
    allowed = lambda r: {short(a["id"]): a["role"] for a in r.get("scope_authorization") or [] if a.get("role") and a["id"] not in (r.get("prior_period_excluded_evidence") or [])}
    if new: g["G1"] = [x for x, bad in (("exit code", status["exit_code"] != 0), ("cost", status["spent"]["usd_at_the_gate_rates"] > LIMIT), ("unknown usage", status["spent"]["not_settled"]), ("four-category file", not four.is_file()), ("report", not (folder / "composer/investigation-report.json").is_file()), ("questions", sorted(recs) != sorted(q["question_id"] for q in read(folder / "composer/investigation-report.json")["questions"])), ("question errors", [q for q, r in recs.items() if r.get("status") != "completed"])) if bad]
    amounts = lambda d: sorted((f["name"], f["period_end"], str(f["value"])) for f in read(d / "structured.json")["validated_facts"])
    g["G2"] = [x for x, bad in (("filing text", sha(folder / "SBUX.html") != sha(SAVED / "SBUX.html")), ("accession", read(folder / "structured.json")["filing"]["accession"] != ARGS[5]), ("verified amounts", amounts(folder) != amounts(SAVED))) if bad]
    g["G3"] = [q for q, r in recs.items() if allowed(r) and not (r.get("sol") or {}).get("parsed")]
    g["G4"] = [x for x, bad in (("p0272 authorized", "p0272" in allowed(recs["Q_REV_001"])), ("p0272 shown as an explanation", any(short(x["id"]) == "p0272" for x in shown["Q_REV_001"]["explanations"]))) if bad]
    g["G5"] = [] if "p0327" in allowed(recs["Q_OCF_001"]) else ["p0327 not authorized"]
    layer3 = L3.one((str(folder), None)); g["G6"] = layer3.get("failed", [layer3.get("skipped")])
    g["G7"] = []; answers = {}
    for q, r in recs.items():
        final = final_of(r); answers[q] = {"authorized": allowed(r), "second_review": [short(i) for i in (r.get("second_review") or {}).get("passages", [])], "sol": bool(r.get("sol")), "cause": shown[q]["cause"], "supported_block": [[short(x["id"]), x["support"]] for x in shown[q]["explanations"]], "sentences": [], "saved_run": {"authorized": allowed(old[q]) if q in old else None, "sentences": [c["claim"] for c in (final_of(old[q]) or {}).get("claims", [])] if q in old else None}}
        if not final: continue
        evidence = {e["id"]: e["text"] for e in r.get("evidence") or []}; context = {m["metric_id"]: m for m in r["final_input"]["financial_context"]}
        for c in final["claims"]:
            strange = [i for i in c["evidence_ids"] if i not in evidence and i not in context]; related = [json.dumps(m["value"]) for m in context.values() if m["metric_id"] in c["evidence_ids"] or set(m.get("evidence_ids") or []) & set(c["evidence_ids"])]
            lost = untraced(c["claim"], [evidence.get(i, "") for i in c["evidence_ids"]] + related); answers[q]["sentences"].append({"text": c["claim"], "evidence": [short(i) for i in c["evidence_ids"]], "numbers_not_found": lost})
            if strange or lost: g["G7"].append([q, strange, lost, c["claim"][:120]])
        answers[q]["open_questions"] = final.get("open_questions")
    return {"folder": folder.relative_to(EXP).as_posix(), "problems": g, "passed": {k: not v for k, v in g.items()}, "layer3_items_checked": sum(layer3.get("checked", {}).values()), "status": status, "questions_same_selection_as_the_saved_run": sorted(recs) == sorted(old), "answers": answers}


if __name__ == "__main__":
    if sys.argv[1] == "preflight": print(json.dumps(preflight(), indent=1))
    elif sys.argv[1] == "freeze": save("FREEZE.json", {"frozen_before_the_run": True, "files": {f: sha(HERE / f) for f in ("PLAN.zh-TW.md", "run_live.py")}, "preflight": preflight()}); print("frozen")
    elif sys.argv[1] == "run": run()
    elif sys.argv[1] == "score": result = score(sys.argv[2] if len(sys.argv) > 2 else OUT); (len(sys.argv) > 2) or save("results.json", result); print(json.dumps(result, ensure_ascii=False, indent=1))
