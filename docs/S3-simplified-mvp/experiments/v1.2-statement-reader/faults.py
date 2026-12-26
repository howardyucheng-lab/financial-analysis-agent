"""Fault injection for reader B, without Company Facts (the harder setting).  python faults.py
Each fault damages one tagged amount or one statement of a real filing; afterwards no affected value may be 'verified'
with an amount different from the undamaged one, and a contradicted value may not be 'verified' at all."""
import collections, copy, json, re, sys
from concurrent.futures import ProcessPoolExecutor
import sr_common as C
from statement_reader import Reader, METRICS, CORE, _tables
def mini(html, r):
    """The parts the reader uses: header, cover facts and the primary statements with the text before them."""
    keep = "".join(re.findall(r"<ix:non(?:Numeric|Fraction)\b[^>]*\bname=[\"']dei:(?:Entity(?:CentralIndexKey|RegistrantName)|Document(?:Type|PeriodEndDate|FiscalYearFocus))[\"'].*?</ix:non(?:Numeric|Fraction)>", html, re.S | re.I))
    ids = [t for k in CORE for t in r.statements[k]["tables"]]; body = "".join("<p>" + html[max(0, a - 7000):a].split(">", 1)[-1].replace("<table", "<div").replace("</table", "</div") + html[a:b] for a, b, n in _tables(html) if n in ids)
    used = set(re.findall(r"contextref=[\"']([^\"']+)", keep + body, re.I))
    ctx = "".join(m[0] for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=[\"']([^\"']+)[\"'][^>]*>.*?</(?:xbrli:)?context>", html, re.S | re.I) if m[1] in used)
    return ctx + "".join(re.findall(r"<(?:xbrli:)?unit\b.*?</(?:xbrli:)?unit>", html, re.S | re.I)) + keep + body
# Speed only: unchanged statements and headings are parsed once per filing.
import functools, statement_reader as SR
SR.plain = functools.lru_cache(4096)(SR.plain); SR._tables = functools.lru_cache(8)(SR._tables); _rows0, _memo = Reader._rows, {}
def _rows(self, raw):
    refs = set(re.findall(r"contextref=[\"']([^\"']+)", raw, re.I)); key = (raw, repr([(i, self.ctx.get(i)) for i in sorted(refs)]), repr(self.units))
    if key not in _memo:
        if len(_memo) > 400: _memo.clear()
        _memo[key] = _rows0(self, raw)
    return _memo[key]
Reader._rows = _rows
def good(r): return {k: v["value"] for k, v in r.values.items() if v["status"] == "verified"}
def fact(r, kind, s): return r.face[kind][s[0]][s[1]]["facts"][s[2]]
def relabel(r, kind, names):
    n = copy.copy(r); n.values, n.reconciliations, n.near = {}, [], {}; faces = [list(rows) for rows in r.face[kind]]; n.face = {**r.face, kind: faces}
    for (t, i, j), (c, full) in names.items():
        row = faces[t][i] = {**faces[t][i]}; row["facts"] = list(row["facts"]); row["facts"][j] = {**row["facts"][j], "concept": c, "name": full}
    n._reconcile(); n._extract(); return n
def run(job):
    c, part = job
    try: full = Reader(C.case_html(c))
    except Exception as e: return c[0], None, repr(e)
    if full.refused: return c[0], None, full.refused
    html = mini(C.case_html(c), full); r = Reader(html); base = good(r); out = collections.defaultdict(lambda: [0, 0, []])
    if base != good(full): return c[0], None, f"mini differs {len(base)} {len(good(full))}"
    if not base: return c[0], None, "nothing verified"
    def test(name, bad, keys, contradicted=True):
        """keys: values touched by the fault."""
        if bad == html: return
        n = Reader(bad); g = {} if n.refused else good(n); out[name][0] += 1
        # An intact second printing of the same amount (another anchor, same value) is still a correct reading.
        leak = [k for k in g if (k in keys and contradicted and not (len(keys) == 1 and g[k] == base.get(k) and n.values[k]["anchor"] != r.values[k]["anchor"]) and not (name.startswith("second copy") and g[k] == base.get(k) == "0")) or (k in base and g[k] != base[k]) or (k not in base and name != "scale word")]
        if leak: out[name][1] += 1; out[name][2].append([sorted(leak)[:4], [g[k] for k in sorted(leak)[:4]]])
    unit_other = '<xbrli:unit id="uEUR"><xbrli:measure>iso4217:EUR</xbrli:measure></xbrli:unit>'
    kinds = {k: [x for x in base if METRICS[x.split("|")[0]][0] == k] for k in CORE}
    ctxs = {i: x for i, x in r.ctx.items()}
    twin = lambda i: next((j for j, x in ctxs.items() if not x["dim"] and x["cik"] == ctxs[i]["cik"] and j != i and x["end"] in r.ends and x["end"] != ctxs[i]["end"] and (x["start"] is None) == (ctxs[i]["start"] is None) and (x["start"] is None or 350 <= __import__("statement_reader")._days(x["start"], x["end"]) <= 380)), None)
    for key in list(base)[part::PARTS]:
        v = r.values[key]; m = re.search(rf"<ix:nonfraction\b[^>]*\bid=[\"']{re.escape(v['anchor'] or '-')}[\"'][^>]*>", html, re.I)
        if not m: out["(no anchor)"][0] += 1; continue
        tag = m[0]; put = lambda new, extra="": html[:m.start()] + new + html[m.end():] + extra; ref = re.search(r"contextref=[\"']([^\"']+)", tag, re.I)[1]; other = twin(ref)
        new_ctx = lambda i, f: re.sub(r"\bid=[\"'][^\"']+[\"']", 'id="FAULT"', f(re.search(rf"<(?:xbrli:)?context\b[^>]*\bid=[\"']{re.escape(ref)}[\"'][^>]*>.*?</(?:xbrli:)?context>", html, re.S | re.I)[0]), count=1)
        to = lambda f: put(tag.replace(ref, "FAULT")) .replace("", "", 0) + new_ctx(ref, f)
        if v["value"] != "0": test("one amount: scale attribute", put(re.sub(r"scale=[\"']-?\d+[\"']", f'scale="{9 - v["scale"]}"', tag)), [key])
        if v["value"] != "0" and key.split("|")[0] != "interest_expense": test("one amount: sign attribute", put(tag.replace(' sign="-"', "") if ' sign="-"' in tag else tag[:-1] + ' sign="-">'), [key])
        if v["value"] != "0" and key.split("|")[0] == "interest_expense": test("interest: tagged negative", put(tag[:-1] + ' sign="-">'), [key])
        test("one amount: another currency", put(re.sub(r"unitref=[\"'][^\"']+[\"']", 'unitRef="uEUR"', tag, flags=re.I), unit_other), [key])
        if other: test("one amount: the other year's period", put(tag.replace(ref, other)), [key])
        test("one amount: another company's CIK", to(lambda x: re.sub(r"(identifier\b[^>]*>\s*)\d+", r"\g<1>999999", x, flags=re.I)), [key])
        test("one amount: segment dimension", to(lambda x: re.sub(r"(</(?:xbrli:)?entity>)", r'<xbrli:segment><xbrldi:explicitMember dimension="a:b">a:c</xbrldi:explicitMember></xbrli:segment>\1', x, flags=re.I)), [key])
        if v["start"]: test("one amount: nine-month period", to(lambda x: re.sub(r"(startDate>\s*)\d{4}-\d\d", lambda q: q[1] + v["start"][:4] + "-" + f"{(int(v['start'][5:7]) + 2) % 12 + 1:02d}", x, flags=re.I)), [key])
        # The metric's concept on every other printed line of the same statement, in place of or next to the true line.
        # Done on the parsed rows (same checks, no second HTML parse), so that every line can be tried.
        kind = METRICS[key.split("|")[0]][0]; spots = [(t, i, j) for t, rows in enumerate(r.face[kind]) for i, q in enumerate(rows) for j, x in enumerate(q["facts"]) if x["end"] == v["end"] and (x["start"] is None) == (v["start"] is None)]
        true = [s for s in spots if fact(r, kind, s)["name"] == v["concept"]]
        for s in spots:
            if s in true: continue
            old = fact(r, kind, s)
            for name, move in (("concept also on a second line", False), ("concept moved to another line", True)):
                n = relabel(r, kind, {s: (v["concept"].split(":")[-1], v["concept"]), **({q: (old["concept"], old["name"]) for q in true} if move else {})}); g = good(n); out[name][0] += 1
                leak = [k for k in g if g[k] != base.get(k, g[k])]
                if leak: out[name][1] += 1; out[name][2].append([leak[:3], [g[k] for k in leak[:3]], next(q for q in n.face[kind][s[0]])["label"] and n.face[kind][s[0]][s[1]]["label"]])
    for k in CORE if part == 0 else ():
        if not kinds[k]: continue
        a, b = next((a, b) for a, b, n in _tables(html) if n in r.statements[k]["tables"]); seg = html[a:b]; pre = max(0, a - 7000)
        if r.declared[k][0]["scale"]:
            w = next(iter(r.declared[k][0]["scale"])); z = {"millions": "thousands", "thousands": "millions"}[w]; test("scale word", html[:pre] + re.sub(w, z, html[pre:b], flags=re.I) + html[b:], kinds[k])
        e0, e1 = r.ends; swap = {i: twin(i) for i, x in ctxs.items() if x["end"] in r.ends and not x["dim"] and twin(i)}
        test("all periods of a statement swapped", html[:a] + re.sub(r"(contextref=[\"'])([^\"']+)", lambda q: q[1] + swap.get(q[2], q[2]), seg, flags=re.I) + html[b:], kinds[k])
        y0, y1 = e0[:4], e1[:4]; head = seg.lower().find("nonfraction"); new = re.sub(rf"\b({y0}|{y1})\b", lambda q: y1 if q[1] == y0 else y0, seg[:head]); test("printed column years swapped", html[:a] + new + seg[head:] + html[b:], kinds[k])
        test("statement title not consolidated", html[:pre] + re.sub(r"consoli", "parent", re.sub(r"(?i)c\s*onsolidated", "parent", html[pre:a])) + re.sub(r"(?i)consolidated", "parent", seg[:head]) + seg[head:] + html[b:], kinds[k])
        double = re.sub(r"(>)(\d)([\d,.]*)(</ix:nonfraction>)", lambda q: q[1] + str(int(q[2]) % 9 + 1) + q[3] + q[4], seg, flags=re.I); test("second copy of the statement with other amounts", html + html[pre:a] + double, kinds[k])
    if part: return c[0], dict(out), len(base)
    test("second registrant on the cover", html + '<ix:nonNumeric name="dei:EntityCentralIndexKey" contextRef="x">0000999999</ix:nonNumeric>', list(base))
    test("not an annual report", re.sub(r"10-K", "10-Q", html), list(base))
    return c[0], {k: v for k, v in out.items()}, len(base)
PARTS = 6    # jobs per filing
if __name__ == "__main__":
    tot = collections.defaultdict(lambda: [0, 0, []]); skip = []
    with ProcessPoolExecutor(18) as ex:
        for cid, o, note in ex.map(run, [(c, i) for c in C.cases() for i in range(PARTS)]):
            if o is None: skip.append([cid, note]) if [cid, note] not in skip else None; continue
            for k, (n, l, d) in o.items(): tot[k][0] += n; tot[k][1] += l; tot[k][2] += [[cid, *x] for x in d]
    json.dump({"faults": {k: {"injected": n, "leaked": l, "details": d} for k, (n, l, d) in tot.items()}, "not_tested": skip}, open(C.HERE / "faults.json", "w", encoding="utf-8"), indent=0)
    for k, (n, l, d) in tot.items(): print(f"{k:50} injected {n:5} leaked {l:4}", d[:4])
    print("TOTAL", sum(v[0] for v in tot.values()), "leaked", sum(v[1] for v in tot.values())); print("not tested", skip)
