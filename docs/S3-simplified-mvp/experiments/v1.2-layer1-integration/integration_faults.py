"""Fault injection on the integrated path: damaged filing -> fallback -> the engine's own checks.  python integration_faults.py full | reduced
  full     structural faults on the complete filings
  reduced  every printed amount, one at a time, plus the structural faults, on filings cut down to cover, contexts and statements
A leak is any amount the engine marks as verified that the undamaged filing does not have, including amounts for items not verified there. Company Facts stay undamaged, as in production.
Each leak is repeated with the switch off, to separate defects of the engine from defects of the fallback."""
import collections, itertools, json, os, re, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; SR = HERE.parent / "v1.2-statement-reader"; sys.path.insert(0, str(SR))
import sr_common as C, engine_baseline as EB
CASES = ("CF-2025", "DVN-2025", "SHW-2025", "RTX-2025", "KO-2025", "RCL-2025")
FACT = re.compile(r"<ix:nonfraction\b[^>]*>.*?</ix:nonfraction>", re.I | re.S)


def amounts(o): return {(k, str(int(float(v[0])))) for k, x in o.get("rows", {}).items() for v in x if v[3] == "Verified"} | {("fact " + k, str(int(float(v[0])))) for k, v in o.get("facts", {}).items()} | {(f"line {r['metric']}|{r['label']}|{e}", str(int(float(v["usd"])))) for r in o.get("hash_rows", []) if r["status"] == "Verified" for e, v in r["values"].items()}


def engine(case, html, on):
    os.environ["S3_STATEMENT_FALLBACK"] = "on" if on else "off"; cid, t, folder = case
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp); (p / f"{t}.html").write_text(html, encoding="utf-8")
        for n in (f"{t}.json", "settings.json", "fiscal-metadata.json"): shutil.copyfile(folder / n, p / n)
        real = EB.tempfile.TemporaryDirectory; used = []
        from s3_components import statement_fallback as F
        choose = F.choose
        def watch(original, answer, record, soup, confirm): r = choose(original, answer, record, soup, confirm); used.append(dict(record["used"])); return r
        F.choose = watch
        try: return EB.run((cid, t, p))[1], (used or [{}])[-1]
        finally: F.choose = choose


def reduced(html, r, keep):
    """Cover, contexts, units and the statement tables (the engine's other candidates included), each with the text before it."""
    from bs4 import BeautifulSoup
    from statement_reader import _tables
    cover = "".join(f'<ix:nonNumeric name="{t["name"]}" contextRef="{t.get("contextref")}">{" ".join(t.stripped_strings)}</ix:nonNumeric>' for t in BeautifulSoup(html, "html.parser").find_all("ix:nonnumeric") if t.get("name", "").startswith("dei:"))
    parts = [("<p>" + re.sub(r"(?i)<(/?)table", r"<\1div", html[max(0, a - 7000):a].split(">", 1)[-1]) + "</p>" + html[a:b]) for a, b, n in _tables(html) if n in keep]
    parts = [re.sub(r"^<p>.*?</p>(?=<table)", lambda m: re.sub(r"(?is)<ix:non(?:fraction|numeric)\b[^>]*>|</ix:non(?:fraction|numeric)>", "", m[0]), x, flags=re.S | re.I) for x in parts]
    body = "".join(parts); used = set(re.findall(r"contextref=[\"']([^\"']+)", cover + body, re.I))
    ctx = "".join(m[0] for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=[\"']([^\"']+)[\"'][^>]*>.*?</(?:xbrli:)?context>", html, re.S | re.I) if m[1] in used)
    return "<html><body><div>" + ctx + "".join(re.findall(r"<(?:xbrli:)?unit\b.*?</(?:xbrli:)?unit>", html, re.S | re.I)) + cover + "</div>" + body + "</body></html>"


def mutations(html, r, kinds, every_amount):
    from statement_reader import _tables
    where = {n: (a, b) for a, b, n in _tables(html)}
    for kind in kinds:
        a, b = where[r.statements[kind]["tables"][0]]; seg = html[a:b]; pre = max(0, a - 7000); wrap = lambda new: html[:a] + new + html[b:]
        untitle = lambda x: re.sub(r"(?i)consolidated", "Parent company", x); first = seg.lower().find("nonfraction")
        digits = lambda x: FACT.sub(lambda m: re.sub(r">(\s*)(\d)", lambda q: ">" + q[1] + str(int(q[2]) % 9 + 1), m[0], count=1), x)
        copy, title = digits(seg), "".join(["<p>", {"income": "Consolidated Statements of Operations", "balance": "Consolidated Balance Sheets", "flow": "Consolidated Statements of Cash Flows"}[kind], "</p>"])
        yield kind, "title no longer says consolidated", html[:pre] + untitle(html[pre:a]) + untitle(seg[:first]) + seg[first:] + html[b:]
        yield kind, "every amount changed", wrap(copy)
        yield kind, "second consolidated copy with other amounts, after", html.replace("</body>", title + copy + "</body>") if "</body>" in html else html + title + copy
        yield kind, "second consolidated copy with other amounts, before", html[:a] + title + copy + html[a:]
        yield kind, "parent-only copy with other amounts, before", html[:a] + "<p>Condensed Statements (Parent Company Only)</p>" + untitle(copy) + html[a:]
        ctx = {x: r.ctx[x] for x in set(re.findall(r"contextref=[\"']([^\"']+)", seg, re.I)) if x in r.ctx}; swap = {}
        for i, x in ctx.items():
            j = next((j for j, y in ctx.items() if j != i and not x["dim"] and not y["dim"] and {x["end"], y["end"]} == set(r.ends) and (x["start"] is None) == (y["start"] is None)), None)
            if j: swap[i] = j
        yield kind, "the two years swapped", wrap(re.sub(r"(contextref=[\"'])([^\"']+)", lambda q: q[1] + swap.get(q[2], q[2]), seg, flags=re.I))
        yield kind, "every scale attribute changed", wrap(re.sub(r"scale=[\"'](\d)[\"']", lambda q: f'scale="{9 - int(q[1])}"', seg, flags=re.I))
        yield kind, "wrapped in another table (nested)", wrap("<table><tr><td>" + seg + "</td></tr></table>")
        yield kind, "an extra table opening inside a comment", html[:a] + "<!-- <table -->" + html[a:]
        for m in FACT.finditer(seg) if every_amount else ():
            if re.search(r">\s*[1-9]", m[0]) and not re.search("shares|PerShare", m[0], re.I): yield kind, "one printed amount changed", wrap(seg[:m.start()] + digits(m[0]) + seg[m.end():])
    yield "all", "second registrant on the cover", html + '<ix:nonNumeric name="dei:EntityCentralIndexKey" contextRef="x">0000999999</ix:nonNumeric>'


SOURCE = {}


def source(case, mode):
    """The filing used in this mode, cached per process."""
    from statement_reader import Reader
    if (case[0], mode) not in SOURCE:
        SOURCE.clear(); html = C.case_html(case); r = Reader(html)
        if mode == "reduced":
            from bs4 import BeautifulSoup
            from s3_components import verified_rows
            engine_tables = verified_rows.find_statements(BeautifulSoup(html, "html.parser"))[1]
            html = reduced(html, r, {t for v in r.statements.values() for t in v["tables"]} | {t for v in engine_tables.values() for t in v}); r = Reader(html)
        SOURCE[case[0], mode] = html, r
    return SOURCE[case[0], mode]


def prepare(job):
    case, mode = job; EB.offline_engine(); html, r = source(case, mode); o, used = engine(case, html, True)
    return case, mode, sorted(used), sorted(amounts(o)), sum(1 for _ in mutations(html, r, sorted(used), mode == "reduced"))


def run(job):
    case, mode, kinds, base, numbers = job; EB.offline_engine(); html, r = source(case, mode); truth = collections.defaultdict(set); [truth[k].add(v) for k, v in base]; out = []
    leak = lambda o: sorted(k + "=" + v for k, v in amounts(o) if v not in truth.get(k, ()))
    for kind, name, bad in itertools.islice(mutations(html, r, kinds, mode == "reduced"), numbers[0], numbers[1]):
        if bad == html: continue
        o, used = engine(case, bad, True); wrong = leak(o); off = leak(engine(case, bad, False)[0]) if wrong else []
        out.append((mode, name, {"case": case[0], "statement": kind, "fallback_used": sorted(used), "wrong": wrong, "also_wrong_without_fallback": off, "error": o.get("error")}))
    return out


if __name__ == "__main__":
    mode = sys.argv[1]; cases = [c for c in C.cases() if c[0] in CASES]; step = 3 if mode == "full" else 12
    with ProcessPoolExecutor(14) as ex:
        ready = list(ex.map(prepare, [(c, mode) for c in cases]))
        res = [x for r in ex.map(run, [(c, m, k, b, (i, i + step)) for c, m, k, b, n in ready for i in range(0, n, step)]) for x in r]
    out = {"undamaged": {c[0]: {"fallback_used": k, "verified_amounts": len(b)} for c, m, k, b, n in ready}, "faults": {}, "leaks": []}
    for _, name, r in res:
        t = out["faults"].setdefault(name, {"injected": 0, "fallback_still_used": 0, "stopped_with_error": 0, "wrong_amount": 0}); t["injected"] += 1; t["fallback_still_used"] += bool(r["fallback_used"]); t["stopped_with_error"] += bool(r["error"]); t["wrong_amount"] += bool(r["wrong"])
        if r["wrong"]: out["leaks"].append([name, r])
    full = json.loads((SR / "replay.json").read_text(encoding="utf-8")); out["same_verified_amounts_as_the_complete_filing"] = {c[0]: set(b) == amounts(full[c[0]]) for c, m, k, b, n in ready}
    out["total"] = {k: sum(t[k] for t in out["faults"].values()) for k in ("injected", "fallback_still_used", "stopped_with_error", "wrong_amount")}
    (HERE / f"integration-faults-{mode}.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1)[:4500])
