"""Acceptance B1, B2, B3 and B6.  python checks.py  ->  checks.json      (offline, no model call, about one minute)
Every saved run that has a filing is classified by the production module; the result is then checked by separate code: amounts are read
again from the whole parsed page, results are recalculated, and passages are compared with the saved question records."""
import json, re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from fractions import Fraction as Fr
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(ROOT / "app")]
CAUSAL = re.compile(r"\b(because|due to|driven|drove|driver|caus\w+|result(?:ed|ing|s)? (?:of|from|in)|led to|leads? to|attributable|thanks to|owing to|explain\w*|reasons?|stems?)\b", re.I)
ABSOLUTE = re.compile(r"\b(?:filing|company|management|10-K)\b[^.]{0,30}\b(?:does not|did not|has not|doesn't|didn't|never|fails? to)\b[^.]{0,12}\b(?:explain|disclose|state|give|provide|say|mention|describe)|no (?:explanation|reason) (?:exists|is given|was given|in the filing)|not (?:disclosed|explained) (?:by|in)", re.I)
flat = lambda s: re.sub(r"\s+", " ", s or "").strip(); letters = lambda s: re.sub(r"\W+", "", s or "").lower()
number = lambda s: D(s.replace(",", "").replace("−", "-").replace("+", "").strip(" xp%")) if s and re.search(r"\d", s) else None


class Page:
    """Second reading of the filing: one full parse of the page, without any function of the production reader."""
    def __init__(self, path):
        from bs4 import BeautifulSoup
        self.soup = BeautifulSoup(path.read_text(encoding="utf-8-sig", errors="replace"), "html.parser"); self.ctx, self.tag = {}, {}
        for c in self.soup.find_all(re.compile(r"(?:^|:)context$")):
            g = lambda n: next((flat(x.get_text()) for x in c.find_all(re.compile(rf"(?:^|:){n}$"))), None)
            self.ctx[c.get("id")] = (g("startdate"), g("enddate") or g("instant"), bool(c.find(re.compile(r"(?:^|:)(?:explicitmember|typedmember)$"))), g("identifier"))
        for t in self.soup.find_all("ix:nonfraction"): self.tag.setdefault(t.get("id"), []).append(t)

    def amount(self, link):
        """(amount with the tag's sign, amount with the printed sign, period end) of the USD tag at a link."""
        found = self.tag.get((link or "").partition("#")[2]) or []
        if len(found) != 1: return None
        t = found[0]; text = re.sub(r"[,\s]", "", t.get_text()); text = "0" if text in {"—", "–", "-"} else text
        v = D(text).scaleb(int(t.get("scale") or 0)); before = t.find_previous(string=True); before = before if before is None or flat(before) else before.find_previous(string=True)
        _, end, dim, _ = self.ctx[t["contextref"]]
        return None if dim or "usd" not in t["unitref"].lower() else (-v if t.get("sign") == "-" else v, -v if flat(before or "").endswith("(") else v, end)

    def row(self, link):
        """Numbers printed in the table row of a link, in order."""
        found = self.tag.get((link or "").partition("#")[2]) or []; tr = found[0].find_parent("tr") if found else None; out = []
        for c in tr.find_all(["td", "th"])[1:] if tr else []:
            y = re.sub(r"[$,\s]", "", c.get_text())
            if re.fullmatch(r"\(?\d+(?:\.\d+)?\)?", y): out.append(D(y.strip("()")) * (-1 if y.startswith("(") else 1))
            elif y in {"—", "–", "-"}: out.append(D(0))
        return out


def near(shown, exact):
    """The printed text is the exact value rounded to its own number of decimals."""
    v = number(shown); return v is not None and abs(Fr(v) - Fr(exact)) <= Fr(1, 2) * Fr(D(1).scaleb(v.as_tuple().exponent))


def figure(c, page):
    """Recalculate one figure from the amounts on the page. Returns the list of problems."""
    vals = [page.amount(i["link"]) for i in c["inputs"]]
    if None in vals: return ["an input is not on the page"]
    m = [v[0] for v in vals]; name = c["name"]; mil = lambda x: Fr(x) / 10**6; bad = []; per = [v[2] for v in vals]; want = [i["period"] for i in c["inputs"]]
    if per != want: bad.append("input period")
    if not all(near(i["display"], mil(v[0])) or near(i["display"], mil(v[1])) for i, v in zip(c["inputs"], vals)): bad.append("input amount")
    if name.startswith("Net income plus"):
        p = [v[1] for v in vals]; return bad + ([] if sum(p[:-1]) == p[-1] and near(c["current"], mil(p[-1])) else ["sum"])
    if name.endswith("not matched by cash flows"): return bad + ([] if near(c["current"], mil(m[0] + m[2] - m[1] - m[3] - m[4] + m[5])) else ["difference"])
    if len(m) == 4 and "debt" in name:
        a, b = m[0] + m[2], m[1] + m[3]
        if not name.startswith("Change"): return bad + ([] if near(c["current"], mil(a)) and near(c["prior"], mil(b)) else ["sum"])
    elif len(m) == 2: a, b = m
    elif "minus" in name:
        s, r = (Fr(m[0]) - Fr(m[1])) / Fr(m[1]) * 100, (Fr(m[2]) - Fr(m[3])) / Fr(m[3]) * 100
        return bad + ([] if near(c["current"], s) and near(c["prior"], r) and near(c["change"], s - r) else ["growth gap"])
    else:
        x, y = Fr(m[0]) / Fr(m[2]), Fr(m[1]) / Fr(m[3]); k = 100 if c["current"].endswith("%") else 1
        return bad + ([] if near(c["current"], x * k) and near(c["prior"], y * k) and near(c["change"], (x - y) * k) else ["ratio"])
    ok = near(c["current"], mil(a)) and near(c["prior"], mil(b)) and near(c["change"], mil(a - b)) and (not c.get("growth") or near(c["growth"], (Fr(a) - Fr(b)) / Fr(b) * 100))
    return bad + ([] if ok and bool(c.get("growth")) == (b > 0) else ["change"])


def splitting(c, page, engine):
    """Every line equals its row on the page; the lines add up to the engine's amounts; every contribution is recalculated."""
    lines = c["lines"] + c["rest"]; bad = []; unit = None; cur, prior = (engine[c["metric"], k] for k in ("current", "prior")); sales = [engine.get(("revenue", k)) for k in ("current", "prior")]
    for x in lines:
        a = [D(v) for v in x["printed"]]; row = page.row(x["link"]); t = page.tag.get(x["link"].partition("#")[2]) or [None]; unit = D(1).scaleb(int(t[0].get("scale") or 0)) if t[0] is not None else unit
        if row[:2] != a and not (len(row) > 2 and any(row[i:i + 2] == a for i in range(len(row) - 1))): bad.append(f"line {x['label']}: page {row[:3]} shown {x['printed']}")
    total = [sum(x["sign"] * D(x["printed"][i]) for x in lines) * unit for i in (0, 1)]; effect = {}
    for x in lines:
        a, b = (D(v) * unit * x["sign"] for v in x["printed"])
        effect[id(x)] = {"amount": lambda: Fr(a - b) / 10**6, "level": lambda: Fr(a) / Fr(cur) * 100, "margin": lambda: (Fr(a) / Fr(sales[0]) - Fr(b) / Fr(sales[1])) * 100}[c["mode"]]()
        if not near(x["effect"], effect[id(x)]): bad.append(f"contribution {x['label']}")
    if c["mode"] == "margin":                                  # revenue itself has no contribution to a margin and is not listed
        whole = (Fr(cur) / Fr(sales[0]) - Fr(prior) / Fr(sales[1])) * 100
        if total not in ([cur, prior], [cur - sales[0], prior - sales[1]]): bad.append("total")
    else:
        whole = Fr(100) if c["mode"] == "level" else Fr(cur - prior) / 10**6
        if total != [cur, prior]: bad.append("total")
    if sum(effect.values()) != whole or not near(c["total"], whole): bad.append("sum of contributions")
    if c["rest"] and not near(c["rest_effect"], sum(effect[id(x)] for x in c["rest"])): bad.append("other lines")
    if [abs(effect[id(x)]) for x in lines] != sorted((abs(effect[id(x)]) for x in lines), reverse=True): bad.append("order")
    return bad


def own_words(blocks, cat):
    """Text written by the system in these blocks: labels and quotes taken from the filing are left out."""
    out = []
    def walk(items):
        for x in items:
            if isinstance(x, cat.Text): out.append(f"{x.lead} {x.text}")
            elif isinstance(x, cat.More): out.append(x.title); walk(x.items)
            elif isinstance(x, cat.Table):
                out.extend(x.head); out.extend(c.note for r in x.rows for c in r if c.note and not c.note.startswith("Printed as")); out.extend(c.text for r in x.rows for c in r[:1] if not c.url and x.head[0] in ("Calculation", "USD million"))
    walk(blocks); return out


def references(q, view, cat, n, fail):
    """Every reference in the text leads to an item of block 4; every missing amount leads to an item about this line and year."""
    text = re.sub("“[^”]*”", "", "\n".join(cat.to_markdown(view, q)).split("### Technical record")[0]); have = {int(g["no"][2:]): g for g in q["gaps"]}
    if "block 4" in text.lower(): fail("a reference without a number")
    for first, more, word, last in re.findall(r"[Ss]ee items? 4\.(\d+)((?:, 4\.\d+)*)(?: (and|to) 4\.(\d+))?", text):
        named = [int(first), *map(int, re.findall(r"4\.(\d+)", more)), *([int(last)] if last else [])]; named = list(range(named[0], named[-1] + 1)) if word == "to" else named; n["B3 references that lead to an item"] += len(named)
        [fail("no item", i) for i in named if i not in have]
    for line, end, state, no in q["absent"]:
        n[f"B3 missing amount: {state}"] += 1; g = have.get(int(no[2:])) if no else None
        if (state == "Not requested") != (g is None) or g and (g["metric"] != line or end not in g["periods"] or not g["about"]): fail("missing amount", line, end, state, no)


def one(job):
    folder, titles = job; folder = Path(folder)
    import s3_presentation as P
    from s3_report_composer import compose_run
    from s3_ui import categories as cat
    n, bad, moved = Counter(), [], []; fail = lambda check, *what: bad.append([check, folder.name if folder.parent.name in ("live", "part1") else folder.as_posix()[-60:], *map(str, what)])
    try: report = compose_run(folder); data = P.build(folder, report)
    except Exception as error: return {"skipped": f"{type(error).__name__}: {error}", "run": folder.as_posix()}
    page = Page(folder / f"{report['ticker']}.html"); S = json.loads((folder / "structured.json").read_text(encoding="utf-8")); engine = {}; prior, cur = S["dates"]
    for f in S.get("validated_facts") or []: engine.setdefault((f["name"], f["period_end"]), set()).add(D(str(f["value"])))
    for r in S["rows"]:
        if r["status"] == "Verified" and r["metric"] in ("ocf", "revenue", "operating_income", "inventory"):
            for e, v in r["values"].items(): engine.setdefault((r["metric"].replace("ocf", "operating_cash_flow"), e), set()).add(D(str(v["usd"])))
    known = {(m, k): next(iter(v)) for (m, e), v in engine.items() if len(v) == 1 for k, d in (("current", cur), ("prior", prior)) if d == e}
    cf = folder / f"{report['ticker']}.json"; cf = json.loads(cf.read_text(encoding="utf-8")) if cf.is_file() else None; place = {"facts": "fact", "calculations": "calculation", "explanations": "explanation", "gaps": "gap"}
    view = SimpleNamespace(presentation=data, links={}, link_for=lambda i: ""); filing_text = letters(page.soup.get_text(" "))
    for old, q in zip(report["questions"], data["questions"]):
        qid = q["question_id"]; rec = json.loads((folder / f"{qid}.json").read_text(encoding="utf-8")) if (folder / f"{qid}.json").is_file() else {}; cand = rec.get("candidates") or []; text = {c["id"]: c.get("text") or "" for c in cand}
        items = [(k, x) for k in place for x in q[k]]; n["B1 one category per item, in its own block"] += len(items); [fail("B1 category", qid, k) for k, x in items if x["category"] != place[k]]
        listed = [x["id"] for x in q["explanations"]] + [g["id"] for g in q["gaps"] if g["kind"] == "passage"] + [x["id"] for x in q["record"]["background"]]
        n["B1 no passage in two places"] += len(listed); [fail("B1 passage twice", qid, i) for i, k in Counter(listed).items() if k > 1]
        for f in q["facts"]:
            n["B1 facts equal the tagged amount on the page"] += 1; a = page.amount(f["link"]); v = D(f["value"])
            if a is None or a[2] != f["period"] or v not in (a[:1] if f["metric"] else a[:2]) or not near(f["display"], Fr(v) / 10**6): fail("B1 fact on page", qid, f["name"], f["period"], f["value"], a)
            n["B1 facts are engine-verified"] += 1; in_report = {(D(str(x["value"])), x["period"]) for x in old["verified_findings"] if isinstance(x.get("period"), str)}
            debt = {D(str(x)) for x in ((old["structured_reconciliation"].get("debt_reconciliation") or {}).get(k) for k in ("issuance_usd", "repayment_usd")) if x is not None}
            if not (engine.get((f["metric"], f["period"])) == {v} if f["metric"] else (v, f["period"]) in in_report or v in debt): fail("B1 fact verified", qid, f["name"], f["period"])
            if cf and f["metric"]:
                concept = (page.tag[f["link"].partition("#")[2]][0]["name"]).split(":"); u = ((cf["facts"].get(concept[0]) or {}).get(concept[1]) or {}).get("units", {}).get("USD") or []
                vals = {D(str(y["val"])) for y in u if y.get("accn") == report["filing"]["accession"] and y["end"] == f["period"] and (not y.get("start") or 350 <= (__import__("datetime").date.fromisoformat(y["end"]) - __import__("datetime").date.fromisoformat(y["start"])).days <= 380)}
                n["B1 facts equal SEC Company Facts"] += 1
                if vals != {v}: fail("B1 company facts", qid, f["name"], f["period"], f["value"], vals)
        for c in q["calculations"]:
            if c["kind"] == "figure": n["B1 figures recalculated from the page"] += 1; [fail("B1 figure", qid, c["name"], b) for b in figure(c, page)]
            else: n["B1 split lines equal the page and add up"] += len(c["lines"]) + len(c["rest"]); n["B1 splits"] += 1; [fail("B1 split", qid, c["name"], b) for b in splitting(c, page, known)]
        scope = {}
        for r in rec.get("scope_authorization") or []:
            if r.get("role"): scope.setdefault(r["id"], []).append(r["quote"])
        for x in q["explanations"]:
            n["B1 explanations authorized and word for word"] += 1
            sol = (rec.get("sol") or {}).get("parsed") or {}; claim = [c for c in sol.get("claims") or [] if cand[c["index"] - 1]["id"] == x["id"] and c["basis"] == sol["target_basis"] and c["period_matches"] and c["support"] in ("direct", "partial")]
            n["B1 explanations confirmed as a reason for this measure by the second review"] += 1
            if not claim or (x["support"] == "supported") != any(c["support"] == "direct" for c in claim): fail("B1 reason", qid, x["id"])
            if x["id"] not in scope or x["id"] in (rec.get("prior_period_excluded_evidence") or []) or not x["quotes"] or any(t not in text[x["id"]] or t not in scope[x["id"]] or letters(t) not in filing_text for t in x["quotes"]): fail("B1 explanation", qid, x["id"])
        amounts = {(D(f["value"]), f["period"]) for f in q["facts"]}; derived = {i for c in q["calculations"] for i in c.get("findings") or []}; flagged = {g.get("finding") for g in q["gaps"]}
        for x in old["verified_findings"]:
            n["B2 every number of the current report has a place"] += 1; one_amount = isinstance(x.get("period"), str) and (D(str(x["value"])), x["period"]) in amounts
            conflict = any(x["period"] in g["periods"] for g in q["gaps"] if g["reason"] == "conflict") if isinstance(x.get("period"), str) else False
            if not (one_amount or x["metric_id"] in derived or x["metric_id"] in flagged or conflict): fail("B2 number", qid, x["label"], x["value"], x["period"])
        named = set(scope) | {r["id"] for r in rec.get("scope_authorization") or []} | set(rec.get("prior_period_excluded_evidence") or []) | {c["id"] for c in old["evidence_cards"] if c["id"]}
        named |= {cand[x["index"] - 1]["id"] for x in ((rec.get("sol") or {}).get("parsed") or {}).get("claims") or [] if type(x.get("index")) is int and 0 < x["index"] <= len(cand)}
        named |= {cand[x["evidence_index"] - 1]["id"] for x in ((rec.get("mini") or {}).get("parsed") or {}).get("links") or [] if type(x.get("evidence_index")) is int and 0 < x["evidence_index"] <= len(cand)}
        n["B2 every authorized or rejected passage has a place"] += len(named); [fail("B2 passage", qid, i) for i in named - set(listed)]
        shown_old = {s["id"] for e in old["authorized_explanations"] for s in e["sources"] if s["id"] in text}; now = {x["id"] for x in q["explanations"]}
        why = {g["id"]: g for g in q["gaps"] if g["kind"] == "passage"}; label = "old format" if rec and "scope_authorization" not in rec else "current format"; checked = {r[0]: r[2] for r in q["record"]["recheck"]}
        if now - shown_old: fail("B3 added", qid, now - shown_old)
        for i in shown_old:
            spot = next((x["support"] for x in q["explanations"] if x["id"] == i), None) or why.get(i, {}).get("reason"); n["B3 passages the runs used as an explanation"] += 1; n[f"B3 {label}: now {spot}"] += 1
            moved.append([folder.relative_to(EXP).as_posix(), qid, i[-5:], spot, checked.get(i)])
            if i not in checked or (i not in now and not (why[i]["used_by_run"] and why[i]["history"] and not why[i]["low"])): fail("B3 not disclosed", qid, i)
            if i in now and not checked[i].startswith("accepted"): fail("B3 rejected but shown", qid, i)
        references(q, view, cat, n, lambda *w: fail("B3 reference", qid, *w))
        blocks = {b.category: b.items for b in cat.document(view, q)}; calc = [t for t in own_words(blocks["calculation"], cat)] + [t for k, t in q["summary"] if k == "calculation"]; labels = {x["label"] for c in q["calculations"] if c["kind"] == "split" for x in c["lines"] + c["rest"]}
        for t in calc:
            t = t.replace(cat.CALCULATED, "")
            for l in sorted(labels, key=len, reverse=True): t = t.replace(l, "")
            n["B6 calculation texts without causal words"] += 1
            if CAUSAL.search(t): fail("B6 causal", qid, t)
        words = [re.sub("“.*?”", "", t) for items in blocks.values() for t in own_words(items, cat)] + [re.sub("“.*”", "", t) for _, t in q["summary"]]; n["B6 texts that never claim the filing has no explanation"] += len(words); [fail("B6 absolute", qid, t) for t in words if ABSOLUTE.search(t)]
        main = flat(" ".join(cat._md([x for items in blocks.values() for x in items]) + [t for _, t in q["summary"]])); quotes = flat(" ".join(t for x in q["explanations"] + [g for g in q["gaps"] if g["kind"] == "passage"] for t in x["quotes"]))
        for kind, t in q["record"]["model_text"]:
            n["B6 model text only in the technical record"] += 1
            if len(t) > 25 and flat(t) in main and flat(t) not in quotes: fail("B6 model text", qid, kind, t[:80])
    return {"run": folder.as_posix(), "checked": n, "failed": bad, "questions": len(data["questions"]), "moved": moved}


def main():
    runs = sorted({p.parent for p in EXP.glob("**/structured.json") if list(p.parent.glob("Q_*.json"))}, key=lambda r: -max((p.stat().st_size for p in r.glob("*.html")), default=0)); runs = [r for r in runs if list(r.glob("*.html"))]
    with ProcessPoolExecutor(8) as ex: res = list(ex.map(one, [(str(r), None) for r in runs]))
    done = [r for r in res if "checked" in r]; total = sum((r["checked"] for r in done), Counter()); failed = [b for r in done for b in r["failed"]]
    out = {"runs_with_a_filing": len(runs), "runs_checked": len(done), "questions": sum(r["questions"] for r in done), "not_classified": [[Path(r["run"]).relative_to(EXP).as_posix(), r["skipped"]] for r in res if "skipped" in r], "checked": dict(sorted(total.items())), "failed": len(failed), "failures": failed[:60]}
    out["passages_the_runs_used"] = sorted(m for r in done for m in r["moved"])
    (HERE / "checks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])


if __name__ == "__main__": main()
