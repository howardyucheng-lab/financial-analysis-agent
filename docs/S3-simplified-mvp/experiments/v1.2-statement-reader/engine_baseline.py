"""Reader A: the production extraction, run by calling the engine's own functions offline (network calls raise).
Filings with saved Company Facts run company_validation(); HTML-only filings run run_company() without Company Facts."""
import contextlib, io, json, os, re, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import sr_common as C


def no_network(*a, **k): raise OSError("network disabled in this validation")


def offline_engine():
    os.environ["SEC_USER_AGENT"] = "offline validation"
    import run_s3_mvp as E, urllib.request
    E.urlopen = no_network; urllib.request.urlopen = no_network
    return E


def periods(html):
    """Current and prior annual period ends of an HTML-only filing (undimensioned annual contexts)."""
    from datetime import date
    ends = {}
    for b in re.findall(r"<xbrli:context\b.*?</xbrli:context>", html, re.S | re.I):
        s, e = re.search(r"startDate>\s*([\d-]+)", b, re.I), re.search(r"endDate>\s*([\d-]+)", b, re.I)
        if s and e and "explicitMember" not in b and 350 <= (date.fromisoformat(e[1]) - date.fromisoformat(s[1])).days <= 380: ends[e[1]] = s[1]
    cur = max(ends); prior = max(e for e in ends if e < cur); return cur, prior


def run(case, statements=None, workdir=None):
    """`statements` optionally wraps find_statements (used only for the fallback replay)."""
    E = offline_engine(); S = E.structured; cid, t, folder = case; original = S.find_statements
    if statements: S.find_statements = lambda soup: statements(original, soup)
    log = io.StringIO()
    try:
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(log):
            out = Path(tmp)
            if folder is None:
                html = C.case_html(case); (out / f"{t}.html").write_text(html, encoding="utf-8"); cur, prior = periods(html)
                cik = int(re.sub(r"<[^>]+>", "", re.search(r'name="dei:EntityCentralIndexKey"[^>]*>(.*?)</ix:nonnumeric>', html, re.S | re.I)[1]))
                try: co = S.run_company(out, t, (cik, "0000000000-00-000000", t.lower(), "2099-01-01", cur, prior))
                except Exception as error: return cid, {"error": f"{type(error).__name__}: {error}"}
                co["requirements"] = S.evaluate(co); soup = E.BeautifulSoup((out / f"{t}.html").read_bytes(), "html.parser")
                co["income_statement_basis"] = E.income_statement_basis(soup, cik, [prior, cur], S)
                co["cash_flow_reconciliation"] = E.reconciliation((out / f"{t}.html").read_bytes(), co["filing"], cur, cik, S, income_basis=co["income_statement_basis"])
                supplied, diag, issue = None, None, None
            else:
                for n in (f"{t}.html", f"{t}.json"): shutil.copyfile(folder / n, out / n)
                s = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
                a = SimpleNamespace(**{k: s.get(k) for k in ("ticker", "accession", "stem", "filed", "current", "prior", "cik", "fy", "prior_fy")}, questions=None, concept_mappings=None, output=out)
                f = folder / "fiscal-metadata.json"; m = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {k: {"status": "missing"} for k in ("target", "prior")}
                supplied = not all(x["status"] == "verified" for x in m.values())
                if supplied:  # production stops here; labels are supplied only so that the extraction itself can be compared
                    m = {k: {"fiscal_year": int(e[:4]), "period_end": e, "fiscal_period": "FY", "status": "verified", "source_url": None, "source_fields": None} for k, e in (("target", a.current), ("prior", a.prior))}
                for x in m.values(): x.pop("verified_period_starts", None)
                keep = E.resolve; E.resolve = lambda *_: m; ctx = SimpleNamespace(args=a, out=out); issue = None
                try: E.company_validation(ctx)
                except Exception as error: issue = f"{type(error).__name__}: {error}"
                finally: E.resolve = keep
                if not (out / "structured.json").is_file(): return cid, {"error": issue}
                co = json.loads((out / "structured.json").read_text(encoding="utf-8")); diag = json.loads((out / "concept-diagnostics.json").read_text(encoding="utf-8")) if (out / "concept-diagnostics.json").is_file() else None
    finally: S.find_statements = original
    prior, cur = co["dates"]; rows = {}
    for r in co["rows"]:
        if r["metric"] in ("revenue", "operating_income", "ocf", "inventory"):
            for e, v in (r["values"] or {}).items(): rows.setdefault({"ocf": "operating_cash_flow"}.get(r["metric"], r["metric"]) + "|" + e, []).append([v["usd"], v["concept"], r["label"], r["status"]])
    facts = {f"{f['name']}|{f['period_end']}": [str(f["value"]), f["concept"]] for f in co.get("validated_facts") or []}
    return cid, {"dates": co["dates"], "cik": co["cik"], "statements": co["statement_matches"], "rows": rows, "unresolved_rows": [[r["metric"], r["label"], r["reason"]] for r in co["rows"] if r["status"] != "Verified"], "facts": facts,
                 "requirements": {q: v["R1"]["status"] for q, v in co["requirements"].items()}, "basis": co["income_statement_basis"]["status"], "basis_periods": co["income_statement_basis"].get("periods"), "ocf_reconciliation": co["cash_flow_reconciliation"]["status"],
                 "labels_supplied": supplied, "facts_step_error": issue, "diagnostics": diag, "company_facts": folder is not None, "hash_rows": co["rows"]}


if __name__ == "__main__":
    cs = C.cases(); res = {}
    with ProcessPoolExecutor(6) as ex:
        for cid, r in ex.map(run, cs): res[cid] = r
    json.dump(res, open(C.HERE / "engine-baseline.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    for c in cs:
        r = res[c[0]]
        if "error" in r: print(c[0], "ERROR", r["error"]); continue
        # reproduction of the saved production output
        same = ""
        if c[2] and (c[2] / "structured.json").is_file():
            s = json.loads((c[2] / "structured.json").read_text(encoding="utf-8")); sf = {f"{f['name']}|{f['period_end']}": str(f["value"]) for f in s.get("validated_facts") or []}
            same = f"rows same {json.dumps(s['rows'], sort_keys=True) == json.dumps(r['hash_rows'], sort_keys=True)} facts same {sf == {k: v[0] for k, v in r['facts'].items()}} ({len(sf)})"
        print(c[0], {k: len(v) for k, v in r["statements"].items()}, "rows", len(r["rows"]), "facts", len(r["facts"]), r["basis"], r["ocf_reconciliation"], "SUPPLIED" if r["labels_supplied"] else "", r["facts_step_error"] or "", same)
