"""Acceptance A1, A2, A3, A5 and A6 of the Layer 1 integration.  python acceptance.py
Runs the production code (switch off / on / reader broken) on the 38 saved filings with the network disabled and compares it with the
records made before the integration: engine-baseline.json (engine alone) and replay.json (offline replay of approach A)."""
import json, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; SR = HERE.parent / "v1.2-statement-reader"; sys.path.insert(0, str(SR))
import sr_common as C, engine_baseline as EB
NEVER = {"ED", "FE", "WMB", "TKO"}; BROKEN = {"crash": "raise RuntimeError('broken')", "timeout": "import time; time.sleep(60)", "wrong_table": "import json; print(json.dumps({'refused': None, 'table_count': %d, 'statements': {'income': 1, 'flow': 2, 'balance': 3}}))"}


def run(job):
    case, mode = job; os.environ["PYTHONUTF8"] = "1"; EB.offline_engine()
    from s3_components import statement_fallback as F, statement_reader as R
    os.environ[F.SWITCH] = "off" if mode == "off" else "on"; seen = []; real_active, real_locate = F.active, F.locate
    if mode in BROKEN:
        def locate(path, reader=None, timeout=None):
            with tempfile.TemporaryDirectory() as tmp:
                s = Path(tmp) / "reader.py"; code = BROKEN[mode]; s.write_text(code % real_locate(path)["table_count"] if "%d" in code else code, encoding="utf-8")
                return real_locate(path, reader=s, timeout=2 if mode == "timeout" else 60)
        F.locate = locate
    def active(structured, path, filing):
        m = real_active(structured, path, filing); enter = m.__enter__
        class Keep:
            def __enter__(self): rec = enter(); seen.append(rec); return rec
            def __exit__(self, *a): return m.__exit__(*a)
        return Keep()
    F.active = active; hook = None
    if case[2] is None and mode != "off":                    # an HTML-only filing has no Company Facts: production does not use the fallback (nothing confirms the table); mode "position" skips that check
        tmp = tempfile.TemporaryDirectory(); page = Path(tmp.name) / "x.html"; page.write_text(C.case_html(case), encoding="utf-8")
        answer = F.locate(page); rec = {"reader": answer, "used": {}, "not_used": {}}; seen.append(rec); hook = lambda original, soup: F.choose(original, answer, rec, soup, lambda *_: mode == "position")
    try: cid, out = EB.run(case, statements=hook)
    finally: F.active, F.locate = real_active, real_locate
    return cid, mode, json.loads(json.dumps(out)), seen[0] if seen else None


if __name__ == "__main__":
    A, B = (json.loads((SR / n).read_text(encoding="utf-8")) for n in ("engine-baseline.json", "replay.json")); used_before = {c: r.pop("fallback_used", None) for c, r in B.items()}
    cs = C.cases(); cs.sort(key=lambda c: -len(C.case_html(c))); jobs = [(c, m) for m in ("on", "off") for c in cs] + [(c, "position") for c in cs if c[2] is None] + [(c, m) for c in cs for m in BROKEN if c[0] in ("CF-2025", "DVN-2025", "KO-2025", "RTX-2025", "SHW-2025", "HRL")]
    with ProcessPoolExecutor(14) as ex: res = list(ex.map(run, jobs))
    got = {(c, m): (o, r) for c, m, o, r in res}; ids = [c[0] for c in cs]
    verified = lambda o: {(k, v[0], v[1]) for k, x in o.get("rows", {}).items() for v in x if v[3] == "Verified"} | {(k, *v) for k, v in o.get("facts", {}).items()}
    use = {c: {k: [v["engine_candidates"], v["table"]] for k, v in (got[c, "on"][1] or {}).get("used", {}).items()} for c in ids}
    new = {c: sorted(k for k in got[c, "on"][0].get("facts", {}) if k not in A[c].get("facts", {})) for c in ids}
    out = {"filings": len(ids),
           "A1_off_identical_to_engine": sum(got[c, "off"][0] == A[c] and got[c, "off"][1] is None for c in ids), "A1_different": [c for c in ids if got[c, "off"][0] != A[c]],
           "A2_html_only": {"filings": sum(c[2] is None for c in cs), "identical_to_engine": sum(got[c[0], "on"][0] == A[c[0]] for c in cs if c[2] is None), "identical_to_replay_without_the_company_facts_check": sum(got[c[0], "position"][0] == B[c[0]] for c in cs if c[2] is None)},
           "A2_with_company_facts": {"filings": sum(c[2] is not None for c in cs), "identical_to_replay": sum(got[c[0], "on"][0] == B[c[0]] for c in cs if c[2] is not None)},
           "A2_on_identical_to_replay": sum(got[c, "on"][0] == B[c] for c in ids), "A2_different": [c for c in ids if got[c, "on"][0] != B[c]], "A2_same_fallback_use": all(use[c] == (used_before[c] or {}) for c in ids),
           "A2_unchanged_filings": sum(got[c, "on"][0] == A[c] for c in ids), "A2_fallback_used": {c: u for c, u in use.items() if u}, "A2_new_fact_values": {c: n for c, n in new.items() if n},
           "A2_r1_changed": {c: [q for q in A[c]["requirements"] if A[c]["requirements"][q] != got[c, "on"][0]["requirements"][q]] for c in ids if "requirements" in A[c] and A[c]["requirements"] != got[c, "on"][0]["requirements"]},
           "A3_engine_verified_items": sum(len(verified(A[c])) for c in ids), "A3_lost_or_changed": sum(len(verified(A[c]) - verified(got[c, "on"][0])) for c in ids),
           "A5_never": {c: use[c] for c in ids if c.split("-")[0] in NEVER}, "not_used": {c: got[c, "on"][1]["not_used"] for c in ids if (got[c, "on"][1] or {}).get("not_used")},
           "A6_broken_reader_identical_to_engine": {m: [sum(o == A[c] for (c, x), (o, r) in got.items() if x == m), sum(x == m for _, x in got)] for m in BROKEN},
           "A6_records": {f"{c} {m}": [r["reader"].get("error"), r["not_used"]] for (c, m), (o, r) in got.items() if m in BROKEN and c in ("DVN-2025", "HRL")}}
    (HERE / "acceptance.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1))
