"""How many questions would be triggered automatically with and without the Layer 1 fallback (approach A).  python trigger_impact.py
Runs the engine's own validation, screening and selection functions on saved filings. Network disabled, no model call, no engine change."""
import contextlib, io, json, shutil, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-statement-reader"))
import sr_common as C, engine_baseline as EB


def one(job):
    case, fallback = job; cid, t, folder = case; E = EB.offline_engine(); S = E.structured; original = S.find_statements; used, seconds = [], None
    if fallback:
        from statement_reader import Reader
        start = time.perf_counter(); r = Reader(C.case_html(case)); seconds = round(time.perf_counter() - start, 1)
        def find(soup):
            unique, matches = original(soup)
            if r.refused: return unique, matches
            for k, s in r.statements.items():
                if len(matches[k]) == 1 or s["status"] != "unique" or matches[k] and s["tables"][0] not in matches[k]: continue
                i = s["tables"][0]; used.append(k); matches = {**matches, k: [i]}; unique = {**unique, k: (i, dict(enumerate(soup.find_all("table"), 1))[i])}
            return unique, matches
        S.find_statements = find
    try:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            out = Path(tmp); [shutil.copyfile(folder / n, out / n) for n in (f"{t}.html", f"{t}.json")]; s = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
            a = SimpleNamespace(**{k: s.get(k) for k in ("ticker", "accession", "stem", "filed", "current", "prior", "cik", "fy", "prior_fy")}, questions=None, concept_mappings=None, output=out)
            m = json.loads((folder / "fiscal-metadata.json").read_text(encoding="utf-8")) if (folder / "fiscal-metadata.json").is_file() else {}
            if not m or not all(x["status"] == "verified" for x in m.values()): return cid, fallback, {"skipped": "fiscal labels not verified"}
            for x in m.values(): x.pop("verified_period_starts", None)
            E.resolve = lambda *_: m; ctx = SimpleNamespace(args=a, out=out)
            try: E.company_validation(ctx); E.company_screening(ctx)
            except Exception as error: return cid, fallback, {"skipped": f"{type(error).__name__}: {error}"}
            sel = E.build_s3_question_selection(ctx.screening, json.loads(E.QUESTION_BANK.read_text(encoding="utf8")))
            return cid, fallback, {"questions": [q["question_id"] for q in sel["questions"]], "unavailable_signals": len(sel["unavailable_signals"]), "fallback_used": sorted(set(used)), "reader_seconds": seconds}
    finally: S.find_statements = original


if __name__ == "__main__":
    cs = [c for c in C.cases() if c[2] and c[1] != "TKO"]; res = {}
    with ProcessPoolExecutor(12) as ex:
        for cid, f, r in ex.map(one, [(c, f) for c in cs for f in (False, True)]): res.setdefault(cid, {})["with_fallback" if f else "engine_only"] = r
    json.dump(res, open(HERE / "trigger-impact.json", "w", encoding="utf-8"), indent=1)
    for c, r in sorted(res.items()):
        a, b = r["engine_only"], r["with_fallback"]
        if "skipped" in a or "skipped" in b: print(c, a.get("skipped"), b.get("skipped")); continue
        print(c, b["fallback_used"], "questions", len(a["questions"]), "->", len(b["questions"]), "| new", [q for q in b["questions"] if q not in a["questions"]], "| lost", [q for q in a["questions"] if q not in b["questions"]], "| signals unavailable", a["unavailable_signals"], "->", b["unavailable_signals"], "| reader s", b["reader_seconds"])
