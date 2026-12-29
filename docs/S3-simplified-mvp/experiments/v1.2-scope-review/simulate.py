"""Proposal check on saved records: what would change if Sol, not the heading list, judged a scope the rules cannot confirm?
python simulate.py   (free: no network, no model call, no engine change)
Every saved question record is authorized again by today's engine, once as it is and once with the proposed rule for passages refused as
`unconfirmed_financial_scope`. Only saved Sol answers are used, so a passage Sol never saw stays refused and is listed as "needs a Sol call"."""
import collections, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; sys.path.insert(0, str(EXP / "v1.2-authorization-replay"))
os.environ["S3_SECOND_REVIEW"] = "off"
# Company level, with ("reason") or without ("no reason") an explanation of the asked change. 28 of the 36 passages were read earlier (v1.2-scope-feasibility);
# the other 8 (NVDA 2025, NVDA 2026 p0442 and p0520, SBUX 2025 p0267, p0297, p0300) were read for this check. All readings by Claude, still to be checked by the developer.
REASON = {"CF": "p0379 p0380 p0410 p0418 p0423 p0430", "RTX": "p0305 p0422 p0423", "SBUX": "p0346", "UNP": "p0212", "VZ": "p0224", "DVN": "p0287 p0289", "NVDA": "p0442 p0451"}
NO_REASON = {"DVN": "p0281", "NVDA": "p0395 p0403 p0520"}


def one(path):
    import replay as R
    sys.path.insert(1, str(EXP / "v1.2-parser-investigation")); import candidate as K
    log, html = [], {}

    def names():  # the filing's own segments, from its iXBRL tags
        if not html: h = next(Path(path).parent.glob(f"{R.STATE['ctx'].args.ticker}.html")).read_text(encoding="utf-8-sig"); html.update(names=K.scope_names(h, R.segment_members(h)), several=K.several_registrants(h))
        return html

    def proposed(source, span, target, definitions, **kw):
        role, reason = R.ORIGINAL_ROLE(source, span, target, definitions, **kw)
        if reason != "unconfirmed_financial_scope" or target != "consolidated": return role, reason
        c = R.STATE["ctx"]; sol = (c.rec.get("sol") or {}).get("parsed"); path = source.get("section_path") or []; basis = (sol or {}).get("target_basis") or ""
        checks = {"quote_verbatim": bool(span["quote"].strip()) and span["quote"] in source["text"], "heading_is_no_segment": not (path and R.heading_label(path[-1]) in R.STATE["members"]), "sentence_is_not_about_one_segment": not K.segment_subject(span["quote"], names()["names"]), "one_registrant": not names()["several"],
                  "sol_same_scope": bool(sol) and span.get("basis") == basis and basis.startswith("consolidated"), "sol_period": bool(sol) and span.get("period_matches") is True, "sol_support": bool(sol) and span.get("support") in ("direct", "partial")}
        ok = all(checks.values()); log.append({"id": source["id"][-5:], "sol_ran": bool(sol), "accept": ok, "failed": [k for k, v in checks.items() if not v], "python_allows": all(v for k, v in checks.items() if not k.startswith("sol_")), "sol_basis": span.get("basis") if sol else None, "target_basis": basis or None, "quote": span["quote"][:220]})
        return (span["support"], "sol_confirmed_scope") if ok else (role, reason)
    try:
        s = json.loads((Path(path).parent / "settings.json").read_text(encoding="utf-8")); saved, now, _, _ = R.replay(path, candidate=False); before = R.decisions(now)
        keep, R.candidate_role = R.candidate_role, proposed
        try: _, then, _, _ = R.replay(path, candidate=True)
        finally: R.candidate_role = keep
        return {"record": Path(path).relative_to(EXP).as_posix(), "ticker": s["ticker"], "period": s["current"], "qid": Path(path).stem, "sol_ran": bool((saved.get("sol") or {}).get("parsed")), "before": before, "after": R.decisions(then), "log": log}
    except Exception as error: return {"record": str(path)[-80:], "error": f"{type(error).__name__}: {str(error)[:80]}"}


if __name__ == "__main__":
    import replay as R
    with ProcessPoolExecutor(6) as ex: rows = list(ex.map(one, [str(p) for p in R.records()], chunksize=4))
    ok = [r for r in rows if "error" not in r]; print(len(rows), "records,", len(ok), "replayed")
    level = lambda t, i: "company, reason" if i in REASON.get(t, "").split() else "company, no reason" if i in NO_REASON.get(t, "").split() else "part of company"
    cases = collections.defaultdict(lambda: {"seen": 0, "sol_ran": 0, "accepted": 0, "python_allows": 0, "final": set(), "failed": collections.Counter(), "quote": "", "bases": set()})
    for r in ok:
        final = {a[0][-5:]: (a[1], a[2]) for a in r["after"]}
        for x in r["log"]:
            c = cases[r["ticker"], r["period"][:4], r["qid"], x["id"]]; c["seen"] += 1; c["sol_ran"] += x["sol_ran"]; c["accepted"] += x["accept"]; c["python_allows"] += x["python_allows"]; c["failed"].update(x["failed"]); c["quote"] = x["quote"]; c["bases"].add(f"{x['sol_basis']} / {x['target_basis']}" if x["sol_ran"] else "-")
            if x["accept"]: c["final"].add(str(final.get(x["id"])))
    lost = [(r["record"], a) for r in ok for a in r["before"] if a[1] and a[0] not in {b[0] for b in r["after"] if b[1]}]
    out = [{"ticker": k[0], "year": k[1], "qid": k[2], "id": k[3], "level": level(k[0], k[3]), **{n: (sorted(v) if isinstance(v, set) else dict(v) if isinstance(v, collections.Counter) else v) for n, v in c.items()}} for k, c in sorted(cases.items())]
    (HERE / "simulate.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("passages refused only because the scope is not confirmed:", len(out), dict(collections.Counter(x["level"] for x in out)))
    for lv in ("company, reason", "company, no reason", "part of company"):
        g = [x for x in out if x["level"] == lv]; print(f"\n{lv}: Sol saw {sum(x['sol_ran'] > 0 for x in g)} of {len(g)}; proposed rule accepts {sum(x['accepted'] > 0 for x in g)}; Python alone would let through {sum(x['python_allows'] > 0 for x in g)}")
        for x in g:
            if lv != "part of company" or x["accepted"] or x["python_allows"]: print("  ", x["ticker"], x["year"], x["qid"], x["id"], f"seen {x['seen']} sol {x['sol_ran']} accepted {x['accepted']} python lets through {x['python_allows']}", x["final"], x["failed"] if x["sol_ran"] else "needs a Sol call", x["bases"][:3] if x["sol_ran"] else "")
    print("\nauthorizations lost:", len(lost)); newest = {}
    for r in ok: newest.setdefault((r["ticker"], r["period"]), {}).setdefault(r["qid"], r)
    extra = [(k[0], q) for k, qs in newest.items() for q, r in qs.items() if not r["sol_ran"] and r["log"]]; print("questions with a model review:", sum(len(q) for q in newest.values()), "| Sol ran:", sum(r["sol_ran"] for q in newest.values() for r in q.values()), "| would now also go to Sol:", len(extra), extra)
    known = [(k[0], k[1][:4], q) for k, qs in newest.items() for q, r in qs.items() if not r["sol_ran"] and r["log"] and any(a[1] for a in r["before"])]; print("of these, sent anyway with S3_SECOND_REVIEW=on because another passage is accepted:", len(known), known)
