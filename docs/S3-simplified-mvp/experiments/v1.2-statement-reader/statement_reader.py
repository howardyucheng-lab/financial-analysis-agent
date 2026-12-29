"""Reader B: a fallback reader for the three primary statements (experiment only; the engine is not modified).
It finds each statement by its printed consolidated title plus its core accounting lines, takes values from the original
rendered cells, and marks a value 'verified' only when every check in PLAN.zh-TW.md section 4 passes. It never sees reader A."""
import re
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from bs4 import BeautifulSoup
from s3_reconciliation import standalone_interest_label

PL, NI, NIC, NCI = "ProfitLoss", "NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "NetIncomeLossAttributableToNoncontrollingInterest"
OCF, ICF, FCF = ("NetCashProvidedByUsedIn%sActivities" % x for x in ("Operating", "Investing", "Financing"))
EPS = {"EarningsPerShareDiluted": "WeightedAverageNumberOfDilutedSharesOutstanding", "EarningsPerShareBasic": "WeightedAverageNumberOfSharesOutstandingBasic", "EarningsPerShareBasicAndDiluted": "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"}
METRICS = {  # metric: (statement, accepted concepts, words the printed row label must contain)
    "revenue": ("income", ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"], r"^(?!.*\bcosts?\b).*(?:revenue|sales)"),
    "operating_income": ("income", ["OperatingIncomeLoss"], r"^(?!.*(?:non-?operating|other operating|before)).*(?:operating (?:income|profit|earnings|\(?loss)|(?:income|profit|earnings|loss\)?) from operations)"),
    "net_income": ("income", [NI, NIC], r"^(?!.*(?:gross|operating|before)).*(?:net \(?(?:income|earnings|loss)|profit)"),
    "interest_expense": ("income", ["InterestExpense", "InterestExpenseNonoperating"], r"interest"),
    "operating_cash_flow": ("flow", [OCF], r"^(?=.*cash).*operati(?:ng|ons)"),
    "accounts_receivable": ("balance", ["AccountsReceivableNetCurrent"], r"receivable"),
    "inventory": ("balance", ["InventoryNet"], r"inventor"),
    "current_assets": ("balance", ["AssetsCurrent"], r"total current assets"),
    "current_liabilities": ("balance", ["LiabilitiesCurrent"], r"total current liabilities"),
    "current_long_term_debt": ("balance", ["LongTermDebtCurrent"], r"^(?!.*short-term).*(?:debt|borrowing|notes|maturit)"),
    "noncurrent_long_term_debt": ("balance", ["LongTermDebtNoncurrent"], r"debt|borrowing|notes")}
# BC-39: an equal amount under another interest concept is only a candidate until a person approves its accounting meaning.
NEEDS_APPROVAL = {"InterestExpenseNonoperating"}
# Close to a metric but with a different definition: reported for review, never used as the metric.
NEAR = {"revenue": r"^(?!.*Interest).*(?:Revenue|Sales(?!Type))", "interest_expense": r"^(?!.*(?:Minority|Noncontrolling|BeforeIncomeTax)).*Interest|FinancingCosts", "inventory": r"Inventor|MaterialsAndSupplies|OtherAssetsMiscellaneous$", "accounts_receivable": r"Receivables?.*Current", "current_long_term_debt": r"(?:Debt|Borrowings|NotesPayable).*Current$|ShortTermBorrowings", "noncurrent_long_term_debt": r"LongTermDebt|LongTermNotes"}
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
        self.html, self.refused, self.values, self.reconciliations, self.near = html, None, {}, [], {}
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
        self._find(); self._reconcile(); self._extract()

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

    # ---- values on the face of a statement, for reconciliation
    def _get(self, kind, concept, end, unit="USD"):
        v = {f["value"] for rows in self.face[kind] for r in rows for f in r["facts"] if f["concept"] == concept and f["end"] == end and f["unit"] == unit and f["readable"] and f["cik"] == self.cik and (kind == "balance") == (f["start"] is None)}
        return next(iter(v)) if len(v) == 1 else None

    def _note(self, name, kinds, end, left, right, tol):
        if left is None or right is None: return
        self.reconciliations.append({"name": name, "statements": kinds, "end": end, "left": str(left), "right": str(right), "pass": abs(left - right) <= tol})

    def _between(self, kind, a, b, end):
        """Signed amounts of the lines printed between the row of concept a and the row of concept b."""
        for rows in self.face[kind]:
            ia = [i for i, r in enumerate(rows) if any(f["concept"] == a and f["end"] == end for f in r["facts"])]; ib = [i for i, r in enumerate(rows) if any(f["concept"] == b and f["end"] == end for f in r["facts"])]
            if len(ia) == 1 and len(ib) == 1 and ia[0] < ib[0]:
                return [next(f["value"] for f in r["facts"] if f["end"] == end) for r in rows[ia[0] + 1:ib[0]] if any(f["end"] == end and f["value"] is not None and f["unit"] == "USD" for f in r["facts"])]
        return []

    def _unit(self, kind):
        """One unit of the last printed digit: the rounding tolerance per added line."""
        s = [D(10) ** (f["scale"] - f["digits"]) for rows in self.face[kind] for r in rows for f in r["facts"] if f["unit"] == "USD" and f["readable"] and f["value"]]
        return min(s) if s else D(0)

    def _reconcile(self):
        for e in self.ends:
            u = self._unit("income"); g = lambda c, k="income", unit="USD": self._get(k, c, e, unit)
            pl, ni, nic, nci = g(PL), g(NI), g(NIC), g(NCI); total = pl if pl is not None else ni if ni is not None else nic
            if pl is not None and nci is not None and (ni if ni is not None else nic) is not None: self._note("consolidated net income - noncontrolling interests = parent", ["income"], e, pl - nci, ni if ni is not None else nic, 2 * u)
            pre = [f["value"] for rows in self.face["income"] for r in rows for f in r["facts"] if f["concept"].startswith("IncomeLossFromContinuingOperationsBeforeIncomeTaxes") and f["end"] == e and f["value"] is not None]; tax = g("IncomeTaxExpenseBenefit")
            if pre and tax is not None and total is not None:
                extra = self._between("income", "IncomeTaxExpenseBenefit", PL if pl is not None else NI if ni is not None else NIC, e); base = pre[0] - tax
                for v in extra: base += 0 if abs(v - base) <= 2 * u else v                          # a printed subtotal is not added again
                self._note("pretax income - tax (+ lines printed below tax) = net income", ["income"], e, base, total, 3 * u)
            holders = next((x for x in (nic, ni, pl) if x is not None), None)
            for eps in ("EarningsPerShareBasic", "EarningsPerShareBasicAndDiluted", "EarningsPerShareDiluted"):   # diluted only if basic is absent: its numerator may assume conversions
                x, n = g(eps, unit="USD/share"), g(EPS[eps], unit="shares")
                if x and n and holders is not None: self._note(f"net income / shares = {eps}", ["income"], e, holders / n, x, max(D("0.011"), abs(x) * D("0.015"))); break
            rev = next((g(c) for c in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet") if g(c) is not None), None)
            if rev is not None:
                cost = next((g(c) for c in ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization") if g(c) is not None), None)
                if cost is not None and g("GrossProfit") is not None: self._note("revenue - cost of sales = gross profit", ["revenue"], e, rev - cost, g("GrossProfit"), 2 * u)
                ce = g("CostsAndExpenses"); preC = [f["concept"] for rows in self.face["income"] for r in rows for f in r["facts"] if f["concept"].startswith("IncomeLossFromContinuingOperationsBeforeIncomeTaxes")]
                for c in ["OperatingIncomeLoss"] + preC[:1]:                                        # supporting evidence only: lines in between are not always signed alike
                    t = g(c)
                    if ce is None or t is None: continue
                    m = min((rev - ce, rev - ce + sum(self._between("income", "CostsAndExpenses", c, e))), key=lambda x: abs(x - t))
                    if abs(m - t) <= 2 * u: self._note("revenue - total costs (+ lines printed between) = operating or pretax income", ["revenue"], e, m, t, 2 * u); break
                    self.near.setdefault("unfooted", []).append(["revenue - total costs", e, str(m), str(t)])
            f0 = g(PL, "flow") if g(PL, "flow") is not None else g(NI, "flow")
            same = pl if g(PL, "flow") is not None and pl is not None else ni if ni is not None else pl if pl is not None else nic
            if f0 is not None and same is not None: self._note("cash-flow opening net income = income statement", ["income", "flow"], e, f0, same, self._unit("flow") + u)
            parts = [g(c, "flow") for c in (OCF, ICF, FCF)]
            moved = [f["value"] for rows in self.face["flow"] for r in rows for f in r["facts"] if re.match(r"Cash.*PeriodIncreaseDecrease", f["concept"]) and f["end"] == e and f["value"] is not None]
            fx = [f["value"] for rows in self.face["flow"] for r in rows for f in r["facts"] if re.match(r"EffectOfExchangeRate", f["concept"]) and f["end"] == e and f["value"] is not None]
            if all(x is not None for x in parts) and moved: s = sum(parts); self._note("operating + investing + financing (+ FX) = change in cash", ["flow"], e, min((s, s + (fx[0] if fx else 0)), key=lambda x: abs(x - moved[0])), moved[0], 4 * self._unit("flow"))
            cash = {f["value"] for rows in self.face["flow"] for r in rows for f in r["facts"] if f["start"] is None and f["end"] == e and "Cash" in f["concept"]} & {f["value"] for rows in self.face["balance"] for r in rows for f in r["facts"] if f["end"] == e and "Cash" in f["concept"]}
            if len(cash) == 1: self._note("ending cash on the cash-flow statement = balance sheet", ["flow", "balance"], e, next(iter(cash)), next(iter(cash)), D(0))
            b = self._unit("balance"); self._note("assets = liabilities and equity", ["balance"], e, g("Assets", "balance"), g("LiabilitiesAndStockholdersEquity", "balance"), b)
            for total_c, name in (("AssetsCurrent", "current asset lines = total current assets"), ("LiabilitiesCurrent", "current liability lines = total current liabilities")): self._foot(total_c, name, e, b)

    def _foot(self, total_c, name, e, unit):
        for rows in self.face["balance"]:
            line = [(f["concept"], f["value"]) for r in rows for f in r["facts"][:9] if f["end"] == e and f["start"] is None and f["unit"] == "USD" and f["value"] is not None]
            at = [i for i, (c, _) in enumerate(line) if c == total_c]
            if len(at) != 1: continue
            begin = next((i + 1 for i in range(at[0] - 1, -1, -1) if line[i][0] in ("Assets", "AssetsNoncurrent", "LiabilitiesAndStockholdersEquity")), 0); add = []
            for c, v in line[begin:at[0]]:
                k = next((k for k in range(2, len(add) + 1) if abs(sum(add[-k:]) - v) <= unit and v), None)          # a printed subtotal of the lines above it
                if k is None: add.append(v)
            if len(add) >= 2 and abs(sum(add) - line[at[0]][1]) <= 3 * unit: self._note(name, [total_c], e, sum(add), line[at[0]][1], 3 * unit)
            else: self.near.setdefault("unfooted", []).append([name, e, str(sum(add)), str(line[at[0]][1])])   # not evidence of an error: section starts differ

    def _column_period(self, rows, instant):
        """Function: column position -> the period printed there. A separate "$" cell shifts an amount by a column, so the nearest usual column counts."""
        n = {}
        for r in rows:
            for x in r["facts"]:
                if (x["start"] is None) == instant: n.setdefault(x["end"], {}).setdefault(x["col"], 0); n[x["end"]][x["col"]] += 1
        usual = {e: max(c, key=lambda k: (c[k], -k)) for e, c in n.items()}
        def period(col):
            d = sorted((abs(col - u), e) for e, u in usual.items()); return d[0][1] if len(d) == 1 or d[0][0] < d[1][0] else None
        return period

    def _own_column(self, rows, f): return self._column_period(rows, f["start"] is None)(f["col"]) == f["end"]

    def _is_total_revenue(self, rows, r, f):
        """No larger amount is printed in this column above the first cost or expense line: a component is not total revenue."""
        num = lambda t: D(re.sub(r"[^\d.]", "", t) or "0") if re.fullmatch(r"[\s$(),.\d-]*\d[\s$(),.\d-]*", t) else D(0)
        stop = next((i for i, x in enumerate(rows) if re.search(r"\b(?:costs?|expenses?)\b", x["printed_label"], re.I)), len(rows))
        period = self._column_period(rows, False); here = [num(t) for x in rows[:stop] for c, t in x["grid"].items() if c and not re.fullmatch(r"\s*(?:19|20)\d\d\s*", t) and period(c) == f["end"]]
        return rows.index(r) < stop and num(r["grid"][f["col"]]) >= max(here, default=D(0))

    def _section(self, rows, metric, r):
        """Current items stand above the printed current total of their side; long-term debt stands below it."""
        i = rows.index(r); at = lambda c: next((k for k, x in enumerate(rows) if any(f["concept"] == c for f in x["facts"])), None); ca, cl = at("AssetsCurrent"), at("LiabilitiesCurrent")
        if metric in ("accounts_receivable", "inventory"): return ca is not None and i < ca
        if metric == "current_long_term_debt": return ca is not None and cl is not None and ca < i < cl
        return cl is not None and i > cl if metric == "noncurrent_long_term_debt" else True

    def _tied_scale(self, kind, e):
        """No unit is printed on this statement: return the unit of a statement that prints one and that an amount ties to."""
        ok = lambda k: self.declared.get(k) and all(len(d["scale"]) == 1 for d in self.declared[k]); tie = lambda n: any(x["pass"] and x["end"] == e and x["name"].startswith(n) for x in self.reconciliations)
        unit = lambda k: next(iter(self.declared[k][0]["scale"]))
        flow = unit("flow") if ok("flow") else unit("income") if ok("income") and tie("cash-flow opening net income") else None
        return flow if kind == "flow" else flow if kind == "balance" and tie("ending cash") else None

    # ---- the metrics
    def _extract(self):
        word = {"thousands": 3, "millions": 6, "billions": 9}
        for metric, (kind, concepts, label_rx) in METRICS.items():
            for e in self.ends:
                key = f"{metric}|{e}"; st = self.statements[kind]
                if st["status"] == "not_found": self.values[key] = {"status": "unavailable", "reason": "statement_not_found"}; continue
                found = [(t, r, f) for t, rows in enumerate(self.face[kind]) for r in rows for f in r["facts"] if f["concept"] in concepts and f["end"] == e and (kind == "balance") == (f["start"] is None) and f["name"].startswith("us-gaap:")]
                pick = [x for x in found if x[2]["concept"] == NI] or found if metric == "net_income" else found
                if metric == "revenue" and len({x[2]["value"] for x in pick}) > 1:                      # several revenue lines: only an explicit printed total decides
                    big = max(x[2]["value"] or 0 for x in pick); tot = [x for x in pick if x[2]["value"] == big and re.match(r"\s*total\b", x[1]["label"], re.I)]; pick = tot or pick
                if not pick:
                    near = sorted({(f["name"], r["label"], f["cell"]) for rows in self.face[kind] for r in rows for f in r["facts"] if metric in NEAR and re.search(NEAR[metric], f["concept"]) and f["end"] == e and f["unit"] == "USD"})
                    split = any(re.search(rf"name=[\"'][\w-]+:(?:{'|'.join(concepts)})[\"']", self.html[a:b]) for a, b, n in _tables(self.html) if n in st["tables"])
                    self.values[key] = {"status": "unavailable", "reason": "different_definition_on_face" if near else "listed_only_by_segment" if split else "no_matching_line_identified", **({"near": [list(x) for x in near[:4]]} if near else {})}; continue
                t, r, f = pick[0]; dec = self.declared[kind][t]; want = self.cur if e == self.cur[1] else self.prior
                order = list(dict.fromkeys(x["end"] for q in self.face[kind][t] for x in q["facts"] if (x["start"] is None) == (f["start"] is None))); yrs = list(dict.fromkeys(dec["years"]))
                pos = order.index(e); header = pos < len(yrs) and yrs[pos] in self.labels[e]
                ck = {"single_value": len({x[2]["value"] for x in pick}) == 1, "entity": f["cik"] == self.cik, "period": f["start"] is None or (f["start"], f["end"]) == want, "column_year": header, "currency": f["unit"] == "USD",
                      "printed_scale": word.get(next(iter(dec["scale"])) if len(dec["scale"]) == 1 else self._tied_scale(kind, e) if not dec["scale"] else None) == f["scale"], "printed_value": f["readable"], "printed_sign": f["readable"] and (f["value"] >= 0 if metric == "interest_expense" else f["sign_agrees"]),   # an expense printed in parentheses is a deduction
                       "own_column": self._own_column(self.face[kind][t], f), "row_label": bool(re.search(label_rx, re.sub(r"\([^()]*\bnotes?\b[^()]*\)", "", r["label"], flags=re.I), re.I))}
                if metric == "revenue": ck["total_not_component"] = self._is_total_revenue(self.face[kind][t], r, f)
                if metric == "accounts_receivable":                                                    # with several receivable lines the company's tag alone would decide
                    rows = self.face[kind][t]; stop = next((i for i, x in enumerate(rows) if any(y["concept"] == "AssetsCurrent" for y in x["facts"])), len(rows))
                    ck["only_similar_line"] = sum(bool(re.search("receivable", x["label"], re.I)) and any(y["end"] == e for y in x["facts"]) for x in rows[:stop]) == 1
                if kind == "balance": ck["section"] = self._section(self.face[kind][t], metric, r)
                if metric == "net_income":
                    pl, nci = self._get("income", PL, e), self._get("income", NCI, e); own = f["value"]
                    ck["accounting_basis"] = f["concept"] == NI if f["concept"] == NI else own is not None and pl is not None and abs(pl - (nci or 0) - own) <= 2 * self._unit("income")
                    ck["accounting_basis"] = ck["accounting_basis"] and not re.search(r"noncontrolling|non-controlling", r["label"], re.I)
                    shares = [x for x in self.reconciliations if x["end"] == e and x["name"].startswith("consolidated net income - noncontrolling")]
                    if any(x["concept"] == NCI and x["end"] == e for rows in self.face["income"] for q in rows for x in q["facts"]): ck["parent_share"] = bool(shares) and all(x["pass"] for x in shares)   # a printed noncontrolling line must be deducted
                if metric == "interest_expense": ck["accounting_basis"] = standalone_interest_label(r["label"]); ck["concept_needs_approval"] = f["concept"] not in NEEDS_APPROVAL
                tags = {kind} if kind != "balance" else {"balance"}
                recs = [x for x in self.reconciliations if x["end"] == e and (kind in x["statements"] or (metric == "revenue" and "revenue" in x["statements"]))]
                ck["reconciliation"] = any(x["pass"] for x in recs) and all(x["pass"] for x in recs)
                bad = [k for k, v in ck.items() if not v]
                self.values[key] = {"status": "review" if bad else "verified", "reason": ",".join(bad) or "all_checks_passed", "value": str(f["value"]) if f["value"] is not None else None, "concept": f["name"], "label": r["label"], "cell": f["cell"], "table": st["tables"][t], "row": r["row"], "start": f["start"], "end": e, "unit": f["unit"], "scale": f["scale"],
                                    "anchor": f["anchor"], "multiple_tables": st["status"] == "multiple", "metric_specific_reconciliation": [x["name"] for x in recs if x["pass"] and (metric == "revenue" and "revenue" in x["statements"] or metric == "net_income" and "income" in x["statements"] or metric == "operating_cash_flow" and "flow" in x["statements"])]
                                    + [x["name"] for x in self.reconciliations if x["end"] == e and x["pass"] and ("AssetsCurrent" in x["statements"] and metric in ("current_assets", "inventory", "accounts_receivable") or "LiabilitiesCurrent" in x["statements"] and metric in ("current_liabilities", "current_long_term_debt"))]}

    def check_company_facts(self, payload, accession):
        """SEC Company Facts of the same filing must agree when it holds the same concept and period."""
        for v in self.values.values():
            if v["status"] == "unavailable" or v.get("value") is None: continue
            p, c = v["concept"].split(":"); rows = payload.get("facts", {}).get(p, {}).get(c, {}).get("units", {}).get("USD", [])
            api = {D(str(x["val"])) for x in rows if x.get("accn") == accession and x.get("start") == v["start"] and x.get("end") == v["end"]}
            v["company_facts"] = "match" if api == {D(v["value"])} else "absent" if not api else "conflict"
            if v["company_facts"] == "conflict": v["status"] = "review"; v["reason"] = "company_facts_conflict"

    def result(self):
        return {"refused": self.refused, "periods": None if self.refused else [self.cur, self.prior], "statements": self.statements, "values": self.values, "reconciliations": self.reconciliations, "unfooted": self.near.get("unfooted", []), "declared": {k: [{"scale": sorted(x["scale"]), "years": x["years"][:4]} for x in v] for k, v in self.declared.items()}}


def read(html, company_facts=None, accession=None):
    r = Reader(html)
    if company_facts and not r.refused and int(company_facts["cik"]) == int(r.cik): r.check_company_facts(company_facts, accession)
    elif company_facts and not r.refused: r.refused = "company_facts_cik_mismatch"; r.values = {}
    return r.result()
