"""No model call: saved answers of the second model, decided by the engine with S3_MEASURE_CHECK off ("today") and on ("new").
The development experiments wrapped the engine; this one uses the engine itself, so it also checks that the change was carried over correctly.
  python decide_again.py answers   the 46 answers of the scope check and the 24 of the requirement text test     -> answers.json
  python decide_again.py labels    the 76 confirmed labels with invented answers: right names, conflicting names -> labels.json
  python decide_again.py luna      the saved Luna runs of v1.2-luna-replacement/e2e (first model Luna, 3 filings)    -> luna.json
  python decide_again.py runs      every saved complete run that still has its filing                            -> runs.json
Memory: four processes, each replaced after one or two filings."""
import collections, json, os, sys
from multiprocessing import Pool
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent
sys.path[:0] = [str(EXP.parents[2] / "scripts"), str(EXP.parents[2] / "src"), str(EXP / "v1.2-basis-validation"), str(EXP / "v1.2-prompt-clarity-test"), str(EXP / "v1.2-scope-review-validation")]
SWITCH = "S3_MEASURE_CHECK"; short = lambda i: i.split("-")[-1]; read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def write(name, o): (HERE / name).write_text(json.dumps(o, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def both(f, question, record):
    """{passage: {"today": [role, reason], "new": [role, reason, named]}} for one saved record."""
    import run_s3_mvp as engine
    out = collections.defaultdict(dict)
    for name, value in (("today", ""), ("new", "on")):
        os.environ[SWITCH] = value; os.environ["S3_SECOND_REVIEW"] = "on"
        f.measure_scope = getattr(f, "saved_scope", None) or engine.measure_check.filing_scope(Path(f.page).read_text(encoding="utf-8-sig")); f.saved_scope = f.measure_scope
        for i, rows in f.decide(question, record).items():
            best = next((r for r in rows if r["role"]), rows[0]); out[short(i)][name] = [best["role"], best["reason"]]
    os.environ[SWITCH] = ""
    return dict(out)


def scope_case(name):
    import run_check as P
    f, q, _ = P.filing_of(name); payload = P.sent(name)["payload"]; out = {}
    for k in (1, 2):
        for i, v in both(f, q, {**P.record(name), "sol": {"parsed": P.read(P.HERE / "runs" / f"{name}-{k}.json")["answer"]}, "sol_input": payload}).items(): out.setdefault(i, {})[k] = v
    return name, out


def text_case(name):
    import run_test as T
    f, q, _ = T.P.filing_of(name); out = {}
    for path in sorted((T.HERE / "runs").glob(f"{name}-*-*.json")):
        text, k = path.stem[len(name) + 1:].rsplit("-", 1); a = read(path)["answer"]
        if a: out[f"{text} {k}"] = both(f, q, {**T.P.record(name), "sol": {"parsed": a}, "sol_input": T.sent(name, text)["payload"]})
    return name, out


def answers():
    import run_check as P, run_test as T
    label = read(EXP / "v1.2-evidence-standard/labels-v2.json"); label = {**label["read_by_claude"], **label["confirmed"]}; earlier = read(EXP / "v1.2-basis-validation/replay.json")
    with Pool(4, maxtasksperchild=2) as ex: later = ex.map_async(text_case, list(T.CASES), 1); rows = dict(ex.map(scope_case, [n for n in P.CASES if (P.HERE / "runs" / f"{n}-1.json").exists()], 1)); texts = dict(later.get())
    yes = lambda p, w: [bool((rows[p.split()[0]].get(p.split()[1], {}).get(k) or {}).get(w, [None])[0]) for k in (1, 2)]; good = [p for p in label if label[p] in "AB"]; bad = [p for p in label if label[p] in "CD"]
    out = {"right evidence": len(good), "accepted in both answers": {w: sum(all(yes(p, w)) for p in good) for w in ("today", "new")}, "right evidence accepted today and lost": [p for p in good if sum(yes(p, "new")) < sum(yes(p, "today"))],
           "wrong evidence": len(bad), "wrong evidence accepted at least once": {w: [p for p in bad if any(yes(p, w))] for w in ("today", "new")}, "same as the experiment": {"right": sum(all(yes(p, "new")) for p in good) == earlier["authorized in both answers"]["step 1"], "wrong": [p for p in bad if any(yes(p, "new"))] == earlier["wrongly authorized at least once"]["step 1"]},
           "requirement text test": {n: {t: {p: "/".join(str(sum(bool((v.get(p) or {}).get(w, [None])[0]) for v in vs)) for w in ("today", "new")) + f" of {len(vs)}" for p in sorted({p for v in vs for p in v})} for t in ("today", "clearer") if (vs := [v for k, v in r.items() if k.startswith(t)])} for n, r in texts.items()}}
    write("answers.json", {**out, "cases": rows, "texts": texts}); print(json.dumps(out, ensure_ascii=False, indent=1))


def label_ticker(ticker):
    import run_validation as V
    labels = {k: x["label"] for k, x in V.read(V.HERE / "labels.json")["labels"].items()}; f = V.filing(ticker); f.page = V.EXP / V.FILINGS[ticker][0] / f"{ticker}-prior-10k.html"; out = {}
    for name in (n for n in V.CASES if n.split("-")[0] == ticker):
        qid = V.CASES[name][0]; q = {"question_id": qid, "question": V.bank()[qid]["question"]}; every = dict.fromkeys(V.judged(name), "A"); asked = V.measures.ASKED[qid].replace(" ", "_")
        def accepted(answer, w="new"): return sorted(p for p, v in both(f, q, {**V.record(name), "sol": {"parsed": answer}, "sol_input": V.sent(name, "today")["payload"]}).items() if v.get(w, [None])[0])
        other = {"operating_margin": "operating_income", "operating_income": "operating_margin", "net_income": "net_income_before_noncontrolling_interests", "interest_expense": "interest_expense_net"}.get(asked, "adjusted_free_cash_flow")
        tests = {"right name for every passage": {}, "neighbouring measure": {"basis": other}, "one segment": {"basis": "north_america_segment_" + asked}, "unreadable": {"basis": "something"}, "another year": {"period_matches": False}, "quote not in the text": {"quote": lambda x: x + " (changed)"}, "no support": {"support": "none"}}
        got = {k: accepted(V.made_up(name, every, **c)) for k, c in tests.items()}
        out[name] = {"right": [p.split()[1] for p in V.judged(name) if labels[p] in "AB"], "wrong": [p.split()[1] for p in V.judged(name) if labels[p] in "CD"], **got}
    return out


def labels():
    import run_validation as V
    with Pool(4, maxtasksperchild=1) as ex: rows = {k: v for d in ex.map(label_ticker, sorted(V.FILINGS, key=lambda t: -(V.EXP / V.FILINGS[t][0] / f"{t}-prior-10k.html").stat().st_size), 1) for k, v in d.items()}
    count = lambda k: sum(len(r[k]) for r in rows.values()); first = "right name for every passage"
    out = {"right evidence": count("right"), "right evidence accepted when named right": sum(len(set(r["right"]) & set(r[first])) for r in rows.values()), "right evidence refused by other rules": [f"{n} {p}" for n, r in rows.items() for p in r["right"] if p not in r[first]],
           "wrong evidence": count("wrong"), "wrong evidence refused even if the model names it wrongly": sum(len(set(r["wrong"]) - set(r[first])) for r in rows.values()), "accepted in a conflict test": {k: count(k) for k in ("neighbouring measure", "one segment", "unreadable", "another year", "quote not in the text", "no support")}}
    write("labels.json", {**out, "cases": rows}); print(json.dumps(out, ensure_ascii=False, indent=1))


def run_folder(folder):
    import s3_authorization_recheck as recheck
    folder = Path(folder); ticker = next(p.stem for p in folder.glob("*.html") if "-" not in p.stem); s = recheck.json.loads((folder / "settings.json").read_text(encoding="utf-8")); out = {}
    filing = read(folder / "structured.json").get("filing"); f = recheck._Filing(folder, {"ticker": ticker, "filing": filing}); bank = read(EXP.parent / "question-bank-s3-draft.json")["questions"]
    for path in sorted(folder.glob("Q_*.json")):
        r = read(path)
        if not (r.get("sol") or {}).get("parsed") or path.stem not in f.engine.measure_check.ASKED: continue
        try: rows = both(f, {"question_id": path.stem, "question": bank[path.stem]["question"]}, r)
        except Exception as e: out[path.stem] = {"error": f"{type(e).__name__}: {e}"}; continue
        said = {short(r["candidates"][c["index"] - 1]["id"]): c["basis"] for c in r["sol"]["parsed"]["claims"] if 0 < c["index"] <= len(r["candidates"])}
        out[path.stem] = {p: {**v, "named": said.get(p)} for p, v in rows.items() if v.get("today") != v.get("new")} | {"unchanged": sum(v.get("today") == v.get("new") for v in rows.values()), "accepted": {w: sorted(p for p, v in rows.items() if v.get(w, [None])[0]) for w in ("today", "new")}}
    return folder.relative_to(EXP).as_posix(), s["current"], out


def runs():
    held = {"GOOGL", "NCLH", "CASY", "CVX", "DVA", "FIX", "FSLR", "STLD", "NEE"}; import re
    folders = sorted({p.parent for p in EXP.glob("**/Q_*.json") if not held & set(re.split(r"[^A-Za-z]+", str(p))) and (p.parent / "settings.json").exists() and [h for h in p.parent.glob("*.html") if "-" not in h.stem]})
    folders = [d for d in folders if any((read(q).get("sol") or {}).get("parsed") and q.stem in ("Q_REV_001", "Q_OPI_001", "Q_OPM_001", "Q_NPM_001", "Q_NET_001", "Q_INT_001", "Q_OCF_001", "Q_INV_001", "Q_AR_001") for q in d.glob("Q_*.json"))]
    with Pool(4, maxtasksperchild=2) as ex: got = ex.map(run_folder, list(map(str, folders)), 1)
    write("runs.json", {f: {"year_end": y, **o} for f, y, o in got})
    for f, y, o in got:
        for q, r in o.items():
            if "error" in r: print(f, q, r["error"]); continue
            t, n = r["accepted"]["today"], r["accepted"]["new"]
            if t != n: print(f, y, q, "lost", {p: (r[p]["new"], r[p]["named"]) for p in t if p not in n}, "gained", {p: (r[p]["today"], r[p]["named"]) for p in n if p not in t})
    print(len(got), "runs", sum(len(o) for _, _, o in got), "questions")


def luna_ticker(ticker):
    import s3_authorization_recheck as recheck
    folder = EXP / f"v1.2-e2e-paired/runs/primary/F-forced-{ticker}"; f = recheck._Filing(folder, {"ticker": ticker, "filing": read(folder / "structured.json").get("filing")}); bank = read(EXP.parent / "question-bank-s3-draft.json")["questions"]; out = {}
    for path in sorted((EXP / "v1.2-luna-replacement/e2e/runs/part1").glob(f"*/{ticker}-Q_*.json")):
        r = read(path); qid = path.stem.split("-")[1]
        if not (r.get("sol") or {}).get("parsed"): out[f"{path.parent.name} {path.stem}"] = {"no saved answer of the second model": True}; continue
        rows = both(f, {"question_id": qid, "question": bank[qid]["question"]}, {**r, "sol_input": {}}); said = {short(r["candidates"][c["index"] - 1]["id"]): c["basis"] for c in r["sol"]["parsed"]["claims"] if 0 < c["index"] <= len(r["candidates"])}
        out[f"{path.parent.name} {path.stem}"] = {w: {p: [*v[w], said.get(p)] for p, v in rows.items() if v.get(w, [None])[0]} for w in ("today", "new")}
    return out


def luna():
    with Pool(3) as ex: rows = {k: v for d in ex.map(luna_ticker, ("CF", "RTX", "DVN"), 1) for k, v in d.items()}
    write("luna.json", rows); [print(k, v) for k, v in rows.items() if v.get("today") or v.get("new")]; print(sum("today" in v for v in rows.values()), "of", len(rows), "records have an answer of the second model")


if __name__ == "__main__": {"answers": answers, "labels": labels, "luna": luna, "runs": runs}[sys.argv[1]]()
