"""Step 4 authorization replay under S0/S1/S2/S3/S0A with saved model outputs (no API call), plus the
whole-MD&A injection: every Item 7 passage is offered to the authorization rule as a direct explanation.

  python replay_settings.py replay | inject [--sealed]
"""
import copy, glob, json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import common as C

SETTINGS = {"S0": ((0, 0, 0), False), "S1": ((1, 1, 0), False), "S2": ((1, 1, 1), False), "S3": ((1, 1, 1), True), "S0A": ((0, 0, 0), True)}
PRIMARY = C.EXP / "v1.2-e2e-paired/runs/primary"
E2E = C.EXP / "v1.2-luna-replacement/e2e/runs/part1"


def tasks():
    """[(label, run folder, qid, record with the model outputs)] grouped by run folder."""
    out = {}
    for f in sorted(glob.glob(str(PRIMARY / "*-forced-*" / "Q_*.json"))):
        p = Path(f); out.setdefault(p.parent, []).append((f"paired/{p.parent.name[0]}", p.stem, p))
    for f in sorted(glob.glob(str(E2E / "*" / "*.json"))):
        p = Path(f); t, q = p.stem.split("-", 1)
        out.setdefault(PRIMARY / f"F-forced-{t}", []).append((f"e2e/{p.parent.name}", q, p))
    rows = json.loads((C.EXP / "v1.2-authorization-replay/replay-results.json").read_text(encoding="utf-8"))["rows"]
    for r in rows:
        p = C.EXP / r["record"]
        if r["R0_reproduced"] and PRIMARY not in p.parents and r["ticker"] in C.FILES and r["ticker"] not in C.GROUPS["sealed"]:
            out.setdefault(p.parent, []).append(("history", p.stem, p))
    jobs = [(str(k), [(a, b, str(c)) for a, b, c in v]) for k, v in out.items()]
    return sorted(((k, v[i:i + 14]) for k, v in jobs for i in range(0, len(v), 14)), key=lambda j: -len(j[1]))


def folder(job):
    import candidate as K
    sys.path.insert(0, str(C.EXP / "v1.2-authorization-replay"))
    import replay as R
    G = K.G
    from s3_workflow.routing import needs_sol, review_route
    run_dir, items = Path(job[0]), job[1]
    settings = json.loads((run_dir / "settings.json").read_text(encoding="utf-8")); t = settings["ticker"]
    assert t not in C.REFUSED
    company = json.loads((run_dir / "structured.json").read_text(encoding="utf-8"))
    html = (run_dir / f"{t}.html").read_text(encoding="utf-8-sig")
    names = K.scope_names(html, R.segment_members(html)); combined = K.several_registrants(html)
    docs = {f: K.paths(html, company["filing"], *f) for f in {v[0] for v in SETTINGS.values()}}
    from s3_context_expansion import expand
    rows = []
    for label, qid, path in items:
        saved = json.loads(Path(path).read_text(encoding="utf-8"))
        meta = saved if "fiscal_metadata" in saved else json.loads((run_dir / f"{qid}.json").read_text(encoding="utf-8"))
        row = {"source": label, "ticker": t, "qid": qid, "record": Path(path).relative_to(C.EXP).as_posix(),
               "saved": [[a["id"], a.get("role"), a.get("reason")] for a in saved.get("scope_authorization") or []]}
        top = [c for c in meta["candidates"] if c.get("retrieval_method") != "context_expansion"]
        for name, (flags, a1) in SETTINGS.items():
            ds = docs[flags]; by = {d["id"]: d for d in ds}
            cands = copy.deepcopy(meta["candidates"])
            for c in cands:
                if c["id"] in by:
                    c["section_path"], c["scope_trail"] = by[c["id"]]["section_path"], by[c["id"]]["scope_trail"]
            calls = {k: copy.deepcopy((saved.get(k) or {}).get("parsed")) for k in ("mini", "sol")}

            def invoke(model, effort, budget, output, prompt, payload, record):
                key = "sol" if model == G["SOL"] else "mini" if prompt == G["span"].PROMPT else None
                if key is None or calls[key] is None: raise RuntimeError("no saved output")
                return calls[key]

            rec = {}

            def retrieval(ctx):
                ctx.candidates = cands; rec.update(candidates=cands)

            role = lambda s, l, target, defs, **kw: K.candidate_role(s, l, target, defs, names=names, combined=combined,
                        target_year=meta["fiscal_metadata"]["target"].get("fiscal_year"), **kw)
            G["invoke"], G["question_retrieval"], G["authorization_role"] = invoke, retrieval, role if a1 else K.ORIGINAL_ROLE
            args = SimpleNamespace(**{k: settings.get(k) for k in ("ticker", "current", "prior")}, fiscal_metadata=meta["fiscal_metadata"])
            ctx = G["question_context"](qid, R.BANK[qid], company, ds, None, None, args, rec)
            G["question_r1"](ctx); retrieval(ctx); G["question_review_setup"](ctx)
            if review_route(ctx) == "mini":
                G["question_evaluation"](G["question_mini"], ctx)
                if needs_sol(ctx): G["question_evaluation"](G["question_sol"], ctx)
                if not ctx.failed_evaluation: G["question_evaluation"](G["question_authorization"], ctx)
            row[name] = [[a["id"], a.get("role"), a.get("reason")] for a in rec.get("scope_authorization") or []]
            row[name + "_basis"] = [a.get("accounting_basis_check") for a in rec.get("scope_authorization") or []]
            row[name + "_error"] = rec.get("evaluation_error")
            if not a1:
                try:
                    row[name + "_expansion"] = [c["id"] for c in expand([by.get(c["id"], c) for c in copy.deepcopy(top)], ds)[0]]
                except Exception as e:
                    row[name + "_expansion"] = "error " + type(e).__name__
        rows.append(row)
    return rows


def inject(a):
    t, unseal = a
    import candidate as K
    sys.path.insert(0, str(C.EXP / "v1.2-authorization-replay"))
    import replay as R
    from s3_scope import filing_scope_definitions
    html = C.html(t, unseal); names = K.scope_names(html, R.segment_members(html)); combined = K.several_registrants(html); defs = filing_scope_definitions(html)
    ends = re.findall(r'name="dei:DocumentFiscalYearFocus"[^>]*>(?:<[^>]+>)*\s*(\d{4})', html)
    year = ends[0] if ends else None
    out = {}
    docs = {f: K.paths(html, C.FILING, *f) for f in {v[0] for v in SETTINGS.values()}}
    for name, (flags, a1) in SETTINGS.items():
        for d in docs[flags]:
            span = {"quote": d["text"], "support": "direct"}
            r = K.candidate_role(d, span, "consolidated", defs, names=names, target_year=year, combined=combined) if a1 else K.ORIGINAL_ROLE(d, span, "consolidated", defs)
            out.setdefault(d["id"], {"text": d["text"]})[name] = [r[0], r[1], d["section_path"]]
    keep = {i: x for i, x in out.items() if len({(x[s][0], x[s][1]) for s in SETTINGS}) > 1}
    return t, {"year": year, "combined": combined, "names": {k: sorted(v) for k, v in names.items()}, "authorized": {s: sum(bool(x[s][0]) for x in out.values()) for s in SETTINGS}, "changed": keep}


def main():
    sealed = "--sealed" in sys.argv
    if sys.argv[1] == "replay":
        with ProcessPoolExecutor(8) as ex: rows = [r for x in ex.map(folder, tasks()) for r in x]
        (C.HERE / "replay-settings.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
        groups = {}
        for r in rows: groups.setdefault(r["source"], []).append(r)
        for g, rs in groups.items():
            print(g, len(rs), "S0 reproduces saved:", sum(r["S0"] == r["saved"] for r in rs),
                  "| authorized", {s: sum(bool(x[1]) for r in rs for x in r[s]) for s in SETTINGS},
                  "| expansion differs", {s: sum(r[s + "_expansion"] != r["S0_expansion"] for r in rs) for s in ("S1", "S2")},
                  "| basis differs", {s: sum(r[s + "_basis"] != r["S0_basis"] for r in rs) for s in ("S1", "S2", "S3")})
        seen = {}
        for r in rows:
            for s in ("S1", "S2", "S3", "S0A"):
                for x, y in zip(r["S0"], r[s]):
                    if x != y: seen.setdefault((r["ticker"], r["qid"], x[0][-5:], s, str(x[1:]), str(y[1:])), []).append(r["source"])
        for k, v in sorted(seen.items()): print("  ", *k, "x", len(v), sorted(set(v)))
    else:
        ts = C.GROUPS["sealed"] if sealed else [t for g in ("dev", "regression", "survey") for t in C.GROUPS[g]]
        with ProcessPoolExecutor(8) as ex: res = dict(ex.map(inject, [(t, sealed) for t in ts]))
        (C.HERE / f"inject{'-sealed' if sealed else ''}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        for t, r in res.items(): print(t, r["year"], "combined" if r["combined"] else "", r["authorized"], "changed", len(r["changed"]))


if __name__ == "__main__":
    main()
