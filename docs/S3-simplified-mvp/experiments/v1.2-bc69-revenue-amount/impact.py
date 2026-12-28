"""BC-69: what the comparison by amount changes on every saved filing.  python impact.py   (no network, no model call)
The engine's own validation, screening and selection run on each filing with the statement fallback off and on. Both comparisons (text, amount) get the same
input there. The function has no other effect than its result, so the whole run is repeated with the new comparison only where the two results differ.
The nine final held-out companies are refused by sr_common."""
import contextlib, inspect, io, json, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-statement-reader"))
import sr_common as C, engine_baseline as EB
NEW = '[Decimal(value) for value in fact["api_values"]] != [Decimal(fact["usd"])]'; OLD = 'fact["api_values"] != [fact["usd"]]'


def one(job):
    case, fallback = job; key = f"{case[0]} | fallback {'on' if fallback else 'off'}"; differ = []; before = run(case, True, fallback, differ)
    return key, before, run(case, False, fallback, []) if differ and "skipped" not in before else None


def run(case, text, fallback, differ):
    cid, t, folder = case
    os.environ["S3_STATEMENT_FALLBACK"] = "on" if fallback else "off"; E = EB.offline_engine(); import s3_concept_discovery as D
    source = inspect.getsource(D.verified_revenue_fallback) if not hasattr(D, "_bc69") else D._bc69; D._bc69 = source; assert source.count(NEW) == 1
    space = dict(D.__dict__); exec(source.replace(NEW, OLD), space); old, new = space["verified_revenue_fallback"], D.verified_revenue_fallback
    def both(*a):
        x, y = old(*a), new(*a)
        if x != y: differ.append(1)
        return x if text else y
    E.verified_revenue_fallback = both
    keep = E.resolve
    try:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp); [shutil.copyfile(folder / n, out / n) for n in (f"{t}.html", f"{t}.json")]; s = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
            a = SimpleNamespace(**{k: s.get(k) for k in ("ticker", "accession", "stem", "filed", "current", "prior", "cik", "fy", "prior_fy")}, questions=None, concept_mappings=None, output=out)
            f = folder / "fiscal-metadata.json"; m = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
            if not m or not all(x["status"] == "verified" for x in m.values()): return {"skipped": "fiscal labels not verified"}
            for x in m.values(): x.pop("verified_period_starts", None)
            E.resolve = lambda *_: m; ctx = SimpleNamespace(args=a, out=out)
            try: E.company_validation(ctx); E.company_screening(ctx)
            except Exception as error: return {"skipped": f"{type(error).__name__}: {str(error)[:120]}"}
            co = json.loads((out / "structured.json").read_text(encoding="utf-8")); sel = E.build_s3_question_selection(ctx.screening, json.loads(E.QUESTION_BANK.read_text(encoding="utf8"))); raw = json.loads((out / f"{t}.json").read_text(encoding="utf-8"))
    finally: E.resolve = keep
    facts = {f"{x['name']}|{x['period_end']}": x for x in co["validated_facts"]}; new_ok = {}
    for k, x in facts.items():  # second way: the SEC file itself, read here without the engine
        if x["name"] == "revenue":
            p, n = (x["concept"] if ":" in x["concept"] else "us-gaap:" + x["concept"]).split(":")
            new_ok[k] = {Decimal(str(r["val"])) for r in raw["facts"][p][n]["units"]["USD"] if r["accn"] == x["accession"] and r["end"] == x["period_end"] and r.get("start") == x["period_start"]} == {Decimal(str(x["value"]))}
    rest = json.loads(json.dumps({k: v for k, v in co.items() if k != "validated_facts"}))
    return {"facts": {k: str(x["value"]) for k, x in facts.items()}, "revenue_equals_sec_file": new_ok, "questions": [q["question_id"] for q in sel["questions"]], "unavailable_signals": len(sel["unavailable_signals"]),
                 "screening": json.loads(json.dumps(ctx.screening, default=str)), "rest": rest}


if __name__ == "__main__":
    cs = [c for c in C.cases() if c[2]]; only = sys.argv[1:]; cs = [c for c in cs if not only or c[1] in only]; out = {}
    with ProcessPoolExecutor(8) as ex:
        for k, a, b in ex.map(one, [(c, f) for c in cs for f in (False, True)]):
            if "skipped" in a or b and "skipped" in b: out[k] = {"skipped": a.get("skipped") or b["skipped"]}; print("skipped", k, out[k]["skipped"], flush=True); continue
            b = b or a; new = {n: v for n, v in b["facts"].items() if n not in a["facts"]}
            out[k] = {"new_facts": new, "old_facts_changed_or_lost": [n for n, v in a["facts"].items() if b["facts"].get(n) != v], "revenue_equals_sec_file": b["revenue_equals_sec_file"], "other_company_data_same": a["rest"] == b["rest"],
                "screening_same": a["screening"] == b["screening"], "questions": [a["questions"], b["questions"]], "unavailable_signals": [a["unavailable_signals"], b["unavailable_signals"]]}
    (HERE / ("impact.json" if not only else "impact-partial.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    done = {k: v for k, v in out.items() if "skipped" not in v}; print(len(cs), "filings;", len(done), "of", len(out), "comparisons done")
    for k, v in out.items():
        if "skipped" in v: continue
        if v["new_facts"] or not v["screening_same"] or not v["other_company_data_same"]:
            p, q = v["questions"]; print(k, "| new", v["new_facts"], "| equals SEC file", all(v["revenue_equals_sec_file"].values()), "| signals not computable", v["unavailable_signals"], "| questions", len(p), "->", len(q), "new", [x for x in q if x not in p], "lost", [x for x in p if x not in q], "| rest same", v["other_company_data_same"])
    print("old facts changed or lost:", sum(len(v["old_facts_changed_or_lost"]) for v in done.values()), "| comparisons where nothing changes:", sum(not v["new_facts"] and v["screening_same"] and v["other_company_data_same"] and v["questions"][0] == v["questions"][1] for v in done.values()))
