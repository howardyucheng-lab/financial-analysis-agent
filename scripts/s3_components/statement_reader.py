"""Finds the consolidated income statement, balance sheet and cash-flow statement of a 10-K by position only.

Used by statement_fallback.py when the engine finds no unique statement table. A table qualifies only if its printed title
says it is consolidated and it holds the statement's core lines for the filing's own fiscal year; filings with several
registrants are refused. It returns table numbers, never amounts: the engine reads and verifies every value itself.

The constants, helpers and the methods _periods, _find, _scale, _header and _rows are copied unchanged from the validated
reader (docs: experiments/v1.2-statement-reader/statement_reader.py); tests/test_s3_statement_fallback.py compares them.
The value extraction of that reader is deliberately not included.
"""
import json
import re
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

from bs4 import BeautifulSoup

PL, NI, NIC, NCI = "ProfitLoss", "NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "NetIncomeLossAttributableToNoncontrollingInterest"
OCF, ICF, FCF = ("NetCashProvidedByUsedIn%sActivities" % x for x in ("Operating", "Investing", "Financing"))
EPS = {"EarningsPerShareDiluted": "WeightedAverageNumberOfDilutedSharesOutstanding", "EarningsPerShareBasic": "WeightedAverageNumberOfSharesOutstandingBasic", "EarningsPerShareBasicAndDiluted": "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"}
CORE = {"income": [{PL, NI, NIC}, {"IncomeTaxExpenseBenefit"}, set(EPS)], "flow": [{OCF}, {PL, NI, FCF}], "balance": [{"Assets"}, {"LiabilitiesAndStockholdersEquity"}]}
# Letters only, because some filings split a printed title across tags ("STATEM ENTS").
TITLE = {"income": re.compile(r"consolidated(?:statements?of(?:net|comprehensive|loss|income)*(?:income|operations|earnings|loss)|incomestatements?|resultsofoperations)|statements?ofconsolidated(?:net|comprehensive|loss|income)*(?:income|operations|earnings|loss)"),
         "flow": re.compile(r"consolidated(?:statements?of)?cashflows?|statements?ofconsolidatedcashflows?"),
         "balance": re.compile(r"consolidated(?:balancesheets?|statements?offinancial(?:position|condition)|financialposition)|statements?ofconsolidatedfinancialposition")}
squash = lambda x: re.sub(r"[^a-z]", "", x.lower())
text_of = lambda node: " ".join(node.stripped_strings)
plain = lambda h: " ".join(BeautifulSoup(h, "html.parser").get_text(" ").split())


def _contexts(html):
    out = {}
    for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=[\"']([^\"']+)[\"'][^>]*>(.*?)</(?:xbrli:)?context>", html, re.S | re.I):
        b = m[2]; g = lambda k: (re.search(rf"<(?:xbrli:)?{k}\b[^>]*>\s*(\d{{4}}-\d\d-\d\d)", b, re.I) or [None, None])[1]
        cik = re.search(r"identifier\b[^>]*>\s*0*(\d+)", b, re.I)
        out[m[1]] = {"start": g("startDate"), "end": g("endDate") or g("instant"), "cik": cik and cik[1], "dim": bool(re.search(r"<(?:xbrldi:|(?:xbrli:)?(?:segment|scenario)\b)", b, re.I))}
    return out


def _units(html):
    out = {}
    for m in re.finditer(r"<(?:xbrli:)?unit\b[^>]*\bid=[\"']([^\"']+)[\"'][^>]*>(.*?)</(?:xbrli:)?unit>", html, re.S | re.I):
        me = [x.lower().split(":")[-1] for x in re.findall(r"measure\b[^>]*>\s*([\w:.-]+)", m[2], re.I)]
        out[m[1]] = "USD" if me == ["usd"] and "divide" not in m[2].lower() else "USD/share" if me == ["usd", "shares"] else "shares" if me == ["shares"] else "/".join(me) or "?"
    return out


def _dei(html, name): return re.findall(rf"<ix:non(?:Numeric|Fraction)\b([^>]*\bname=[\"']dei:{name}[\"'][^>]*)>(.*?)</ix:non(?:Numeric|Fraction)>", html, re.I | re.S)


def _tables(html):
    """Top-level tables as (start, end, 1-based number in document order; the number the engine uses)."""
    stack, out, n = [], [], 0
    for m in re.finditer(r"<(/?)table\b", html, re.I):
        if not m[1]: n += 1; stack.append((m.start(), n))
        elif stack:
            a, k = stack.pop()
            if not stack: out.append((a, m.end() + 1, k))
    return out


def _days(a, b): return (date.fromisoformat(b) - date.fromisoformat(a)).days + 1


class Reader:
    def __init__(self, html):
        self.html, self.refused = html, None
        self.statements = {k: {"status": "not_found", "tables": []} for k in CORE}; self.face = {k: [] for k in CORE}; self.declared = {}
        self.ctx, self.units = _contexts(html), _units(html)
        ciks = {re.sub(r"\D", "", plain(b)).lstrip("0") for _, b in _dei(html, "EntityCentralIndexKey")}
        names = {squash(plain(b)) for _, b in _dei(html, "EntityRegistrantName")}
        kind = {plain(b) for _, b in _dei(html, "DocumentType")}
        if len(ciks) != 1: self.refused = "several_registrants" if ciks else "no_registrant_on_cover"; return
        if len(names) > 1: self.refused = "several_registrants"; return
        if kind and not kind <= {"10-K", "10-K/A"}: self.refused = "not_an_annual_report"; return
        self.cik = next(iter(ciks)); self._periods()
        if self.refused: return
        self._find()

    # ---- periods come from the cover facts, not from the caller
    def _periods(self):
        ends = {(c["start"], c["end"]) for a, _ in _dei(self.html, "DocumentPeriodEndDate") for c in [self.ctx.get((re.search(r"contextref=[\"']([^\"']+)", a, re.I) or [0, ""])[1])] if c and c["start"]}
        if len(ends) != 1: self.refused = "cover_period_unclear"; return
        (s, e), = ends
        if not 350 <= _days(s, e) <= 380: self.refused = "cover_period_not_annual"; return
        printed = {plain(b).replace(" ,", ",") for _, b in _dei(self.html, "DocumentPeriodEndDate")}
        for p in printed:
            for f in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
                try:
                    if datetime.strptime(p, f).date().isoformat() != e: self.refused = "cover_date_conflict"
                except ValueError: pass
        before = (date.fromisoformat(s) - timedelta(1)).isoformat()
        pri = {(c["start"], c["end"]) for c in self.ctx.values() if not c["dim"] and c["cik"] == self.cik and c["start"] and c["end"] == before and 350 <= _days(c["start"], c["end"]) <= 380}
        self.cur, self.prior = (s, e), next(iter(pri)) if len(pri) == 1 else None
        if not self.prior: self.refused = "no_contiguous_prior_year"; return
        focus = {plain(b) for _, b in _dei(self.html, "DocumentFiscalYearFocus")}; y = int(next(iter(focus))) if len(focus) == 1 and re.fullmatch(r"20\d\d", next(iter(focus))) else int(e[:4])
        self.labels = {e: {e[:4], str(y)}, before: {before[:4], str(y - 1)}}
        self.ends = [e, before]

    def _find(self):
        for a, b, n in _tables(self.html):
            raw = self.html[a:b]
            if "nonfraction" not in raw.lower(): continue
            have = {m[1] for m in re.finditer(r"name=[\"'][\w-]+:(\w+)[\"']", raw)}
            for kind, core in CORE.items():
                if not all(have & g for g in core): continue
                rows = self._rows(raw); now = {f["concept"] for r in rows for f in r["facts"] if f["end"] == self.cur[1]}
                if not all(now & g for g in core): continue
                near = plain(self.html[max(0, a - 7000):a].split(">", 1)[-1])[-320:]; head = " ".join(r["text"] for r in rows[:4])[:300]
                if not TITLE[kind].search(squash(near) + "|" + squash(head)): self.statements[kind].setdefault("untitled", []).append(n); continue
                self.statements[kind]["tables"].append(n); self.face[kind].append(rows)
                first = next((i for i, r in enumerate(rows) if r["facts"]), 0); top = near[-160:] + " " + " ".join(r["text"] for r in rows[:max(first, 1)])
                self.declared.setdefault(kind, []).append({"scale": self._scale(" ".join(x["text"] for x in rows[:max(first, 1)])) or self._scale(near[-160:]), "years": self._header(rows[:first]) or re.findall(r"\b20\d\d\b", top)})
        for k, s in self.statements.items(): s["status"] = {0: "not_found", 1: "unique"}.get(len(s["tables"]), "multiple")

    @staticmethod
    def _scale(text):
        """The printed unit. In "(in millions, except shares in thousands)" the first word is the unit of the amounts."""
        inside = [m[1].lower() for m in re.finditer(r"\([^()]*?\b(thousands|millions|billions)\b", text, re.I)]
        return {inside[-1]} if inside else {w.lower() for w in re.findall(r"\b(thousands|millions|billions)\b", text, re.I)}

    @staticmethod
    def _header(rows):
        for r in rows:
            y = [v for c in r["cells"] for v in re.findall(r"\b20\d\d\b", c)]
            if len(y) >= 2: return y
        return [v for r in rows for c in r["cells"] for v in re.findall(r"\b20\d\d\b", c)]

    def _rows(self, raw):
        out, section = [], ""
        for i, tr in enumerate(BeautifulSoup(raw, "html.parser").find_all("tr"), 1):
            cells = tr.find_all(["td", "th"], recursive=False); facts = []
            grid, at, where = {}, 0, {}
            for cell in cells: where[id(cell)] = at; grid[at] = text_of(cell); at += int(cell.get("colspan") or 1) if str(cell.get("colspan") or 1).isdigit() else 1
            for cell in cells[1:]:                                             # the first cell is the label and may hold its own tagged amounts
                for tag in cell.find_all("ix:nonfraction"):
                    c = self.ctx.get(tag.get("contextref"))
                    if not c or c["dim"] or not c["end"]: continue
                    lit = text_of(tag).replace(",", "").replace(" ", ""); shown = text_of(cell).replace(",", "").replace("$", "").replace(" ", "").replace("\xa0", "").replace("\u2212", "-").rstrip(")")
                    if re.search("zero", tag.get("format") or "", re.I) or lit in {"-", "\u2014", "\u2013"}: lit = shown = "0"
                    neg = tag.get("sign") == "-"; number = bool(re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", lit)); scale = tag.get("scale", "0")
                    ok = number and shown in {lit, "(" + lit, "-" + lit} and re.fullmatch(r"-?\d+", scale)
                    facts.append({"concept": tag["name"].split(":")[-1], "name": tag["name"], "start": c["start"], "end": c["end"], "cik": c["cik"], "unit": self.units.get(tag.get("unitref"), "?"), "scale": int(scale) if ok else None,
                                  "value": D(lit) * D(10) ** int(scale) * (-1 if neg else 1) if ok else None, "cell": text_of(cell), "readable": bool(ok), "sign_agrees": bool(ok) and (D(lit) == 0 or neg == shown.startswith(("(", "-"))), "digits": len(lit.split(".")[1]) if "." in lit else 0, "anchor": tag.get("id"), "col": where[id(cell)]})
            label = text_of(cells[0]) if cells else ""; tagged = tr.find("ix:nonfraction") is not None
            if label and not tagged and not re.search(r"\d", text_of(tr)[len(label):]): section = label if not out or out[-1]["facts"] or not section else section
            named = f"{section}: {label}".strip() if facts and re.fullmatch(r"(?:total)?", label.strip(), re.I) and section else label
            out.append({"row": i, "text": text_of(tr), "cells": [text_of(c) for c in cells], "label": named, "printed_label": label, "facts": facts, "grid": grid})
        return out


def locate(html):
    """Table numbers (1-based, document order) of the statements found exactly once."""
    r = Reader(html)
    found = {} if r.refused else {k: s["tables"][0] for k, s in r.statements.items() if s["status"] == "unique"}
    return {"refused": r.refused, "table_count": len(re.findall(r"<table\b", html, re.I)), "statements": found,
            "status": {k: s["status"] for k, s in r.statements.items()}}


if __name__ == "__main__":
    print(json.dumps(locate(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))))
