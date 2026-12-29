"""Sort one saved run into four categories: fact, calculation, explanation, gap.   python scripts/s3_presentation.py <run folder>

Input: files already saved by the run (report, structured.json, question records, the filing). No model call, no network.
Output: composer/presentation.json. The investigation report itself is never changed.

Rules, in order (everything that fits none of the first three is a gap):
1. fact         an amount the engine verified, found again in the tag at its own link on the filing page;
2. calculation  arithmetic on such amounts only, or a split that adds up exactly (s3_statement_split.py);
3. explanation  a passage the run accepted, the current engine rules still accept (s3_authorization_recheck.py), and the second
                model review marked as giving the reason, or part of it, for this very measure; quoted word for word;
4. gap          missing, contradictory, unconfirmed or not examined. Every item has a number (4.1, 4.2, ...) that other places refer to.
The net margin question keeps three things apart (BC-88): the arithmetic effect of net income and revenue (calculation), explanations the
same run confirmed for related numbers (block 3, under their own names), and explanations of net margin itself.
Sentences written by a model are kept only under record.model_text.
"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from s3_authorization_recheck import accepted as used_as_explanation, recheck, rule_files
from s3_components import measure_check
from s3_components.statement_reader import NIC, plain
from s3_report_composer import compose_run
from s3_statement_split import REFUSALS, Statements, split

SWITCH = "S3_REPORT_VIEW"
FILE = "composer/presentation.json"
VERSION = 2
TIMEOUT_SECONDS = 120

METRICS = {  # engine name: (name shown, statement)
    "revenue": ("Revenue", "income"), "operating_income": ("Operating income", "income"),
    "net_income": ("Net income (parent company share)", "income"), "interest_expense": ("Interest expense", "income"),
    "operating_cash_flow": ("Operating cash flow", "flow"), "inventory": ("Inventories", "balance"),
    "accounts_receivable": ("Accounts receivable", "balance"), "current_assets": ("Total current assets", "balance"),
    "current_liabilities": ("Total current liabilities", "balance"),
    "current_long_term_debt": ("Long-term debt, current portion", "balance"),
    "noncurrent_long_term_debt": ("Long-term debt, non-current portion", "balance"),
}
QUESTIONS = {  # id: (metrics shown as facts, what an explanation has to be about or None, split)
    "Q_REV_001": (["revenue"], "revenue", ("revenue", "amount")),
    "Q_INV_001": (["inventory"], "inventories", None),
    "Q_INV_002": ([], "inventory write-downs", None),
    "Q_AR_001": (["accounts_receivable"], "receivables", None),
    "Q_OCF_001": (["operating_cash_flow"], "operating cash flow", ("operating_cash_flow", "amount")),
    "Q_OCF_002": (["inventory", "operating_cash_flow"], "the effect of inventories on operating cash flow", None),
    "Q_OCF_003": ([], None, None),
    "Q_OPM_001": (["revenue", "operating_income"], "operating margin", ("operating_income", "margin")),
    "Q_OPI_001": (["operating_income"], "operating income", ("operating_income", "amount")),
    "Q_NPM_001": (["revenue", "net_income"], "net margin", ("net_income", "margin")),
    "Q_NET_001": (["net_income"], "net income", ("net_income", "amount")),
    "Q_CA_001": (["current_assets"], None, ("current_assets", "level")),
    "Q_CA_002": (["current_assets"], "current assets", ("current_assets", "amount")),
    "Q_CL_001": (["current_liabilities"], None, ("current_liabilities", "level")),
    "Q_CL_002": (["current_liabilities"], "current liabilities", ("current_liabilities", "amount")),
    "Q_INT_001": (["interest_expense"], "interest expense", None),
    "Q_DEBT_001": (["current_long_term_debt", "noncurrent_long_term_debt"], "long-term debt", None),
}
SECTIONS = {"Q_CA_001": "current assets", "Q_CL_001": "current liabilities"}
# BC-88: a passage about net income or revenue explains an input of net margin, not net margin. The confirmed explanations of these
# questions are therefore shown under their own names. Nothing is decided again here.
RELATED_QUESTIONS = {"Q_NPM_001": ("Q_OPM_001", "Q_OPI_001", "Q_NET_001", "Q_REV_001")}
# The requirement that saved runs were reviewed with. It also accepted evidence about the inputs of net margin, so a passage accepted under
# it is not known to explain net margin itself.
ACCEPTS_INPUTS = {"Q_NPM_001": "Identify evidence that specifically addresses net margin or its calculation inputs; operating margin evidence alone is insufficient."}
ROW_METRICS = {"ocf": "operating_cash_flow", "revenue": "revenue", "operating_income": "operating_income", "inventory": "inventory"}
STATEMENTS = {"income": "income statement", "balance": "balance sheet", "flow": "cash flow statement"}
# Concepts whose use as the metric is still to be decided by the project developer (V1.2 plan, decision 3).
UNDECIDED = {"net_income": {NIC}, "interest_expense": {"InterestExpenseNonoperating"}}
# Concepts that measure something else: these are net of interest income.
OTHER_MEASURE = {"interest_expense": {"InterestIncomeExpenseNonoperatingNet", "InterestIncomeExpenseNet"}}

NUMBER_GAPS = {  # reason: (label, meaning, next step)
    "definition_pending": ("Definition to be approved", "The {statement} prints this line, but its reporting concept is not approved as {name}. It is not treated as a fact and not used in calculations.", "Decide whether this concept can stand for {name}."),
    "different_definition": ("Different definition", "The {statement} prints a similar line with a different definition. It cannot be used as {name}.", "Decide whether this line is acceptable. If so, show it under its own name."),
    "not_verified": ("Amount not verified", "The engine did not verify {name} for this period, and it does not estimate it.", "Check the {statement} in the filing. The company may use another name for the line."),
    "conflict": ("Two readings differ", "Two readings of {name} gave different amounts. Both are listed and neither is used.", "Compare both amounts with the filing."),
    "not_on_page": ("Amount not found again", "The engine recorded this amount as verified, but it was not found again at its link on the filing page.", "Check the amount in the filing."),
}
PASSAGE_GAPS = {  # reason: (label, meaning, next step), most useful first
    "cause_open": ("Reason not confirmed", "This passage is about {subject} and passed the scope, measure and year checks. It was not confirmed that it gives a reason: it may only state the change. The second model review, which decides this, did not run for this question.", "Read the quote and decide whether it gives a reason for the change."),
    "basis": ("Different accounting basis", "This passage is about net income on another basis than the verified amount, which is the parent company share. It cannot explain that amount.", "Check whether the filing explains the parent company share separately."),
    "measure": ("Different measure", "This passage belongs to an explanation of another measure, not of {subject}.", "Not usable for this question unless the filing links the two measures."),
    "related": ("Explains a related measure", "This passage explains {other}. It was not confirmed as a full explanation of {subject}.", "Decide whether the explanation of {other} also answers this question."),
    "input": ("Not confirmed for net margin itself", "This passage was accepted under a requirement that also allowed evidence about net income and revenue, the inputs of net margin. It was not confirmed that it says why net margin changed.", "Read the passage. If it is about net income or revenue only, it does not answer this question."),
    "basis_open": ("Accounting basis not confirmed", "This passage does not make clear which net income it means. The verified amount is the parent company share.", "Read the surrounding text and confirm the basis."),
    "measure_open": ("Measure not confirmed", "The system could not confirm that this passage is about {subject}.", "Read the surrounding text and confirm the measure."),
    "not_rechecked": ("Could not be checked again", "The saved record is not enough to apply the current checks to this passage.", "Run the question again, or read the passage in the filing."),
    "scope": ("Scope not confirmed", "This passage may relate to the question, but the system could not confirm whether it is about the whole company or one part of it.", "Read the surrounding text and confirm what the passage covers."),
    "pending": ("Waiting for review", "This passage is waiting for a person to confirm it.", "Read the passage and decide."),
    "unfinished": ("Check not finished", "The first review selected this passage, but a later step failed, so it was never checked. It cannot be used to explain the change in {subject}.", "Run the question again."),
    "not_passed": ("Did not pass the checks", "This passage may be relevant, but it did not pass the later checks. It cannot be used to explain the change in {subject}.", "Read the passage and check its subject, period and completeness."),
    "no_reason": ("No reason in this passage", "A model judged that this passage is about {subject} but does not give a reason for the change. That judgement is not verified.", "Background only. Low priority."),
    "other_subject": ("About something else", "A model judged that this passage is about a different subject. That judgement is not verified.", "Background only. Low priority."),
    "period": ("Earlier year only", "The system found that this passage only covers an earlier year.", "Not usable for this comparison."),
}
REASONS = {  # reason code of the engine: reason shown
    "accounting_basis_mismatch": "basis", "unconfirmed_accounting_basis": "basis_open", "financial_metric_mismatch": "measure",
    "unconfirmed_financial_metric": "measure_open", "ambiguous_financial_metric": "measure_open", "unconfirmed_financial_scope": "scope",
    "different_financial_scope": "scope", "earlier_year_only": "period", "text_changed": "not_rechecked", "not_rechecked": "not_rechecked",
}
WITHDRAWN = "The saved run used this passage as an explanation. The current checks do not accept it, so it is listed here. The saved record was not changed."
UNCONFIRMED = "The saved run used this passage as an explanation. The saved record was not changed."
LOW_PRIORITY = {"no_reason", "other_subject", "period"}
CAUSE_TEXT = {
    "not_identified": "No sufficient explanation was identified.",
    "unconfirmed": "No explanation was confirmed. {n} management statement(s) may give a reason.",
    "related": "No sufficient explanation was identified. {n} passage(s) are about a related measure.",
    "candidates_waiting": "No sufficient explanation was identified. {n} candidate passage(s) are waiting for a scope check.",
    "partly_explained": "The explanation covers only part of the change.",
    "not_examined": "The reason was not examined.",
}
CAUSE_REASONS = {  # status of the reason: the passages that lead to it, in this order
    "unconfirmed": ("cause_open", "basis_open", "measure_open", "not_rechecked"), "related": ("basis", "measure", "related", "input"),
    "candidates_waiting": ("scope", "pending"),
}
CELL_STATES = {"conflict": "Conflicting values", "definition_pending": "Pending review", "different_definition": "Not available"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def rounded(value, places):
    value = Decimal(value.numerator) / Decimal(value.denominator) if isinstance(value, Fraction) else Decimal(value)
    return value.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)


def number(value, places=0, signed=False):
    value = rounded(value, places)
    value = abs(value) if value == 0 else value
    return (f"{value:+,}" if signed else f"{value:,}").replace("-", "−")


def percent(value, places=1, signed=False):
    return number(value * 100, places, signed) + "%"


def shown_value(text):
    return Decimal(re.sub(r"[^\d.\-]", "", text.replace("−", "-")))


def rounding(parts, total):
    """A sentence for the reader when displayed parts do not add up to the displayed total. The exact amounts always do."""
    got, want = sum(map(shown_value, parts)), shown_value(total)
    if got == want:
        return None
    unit = re.sub(r"[\d.,+−\-]", "", total)
    unit = unit if unit in ("%", "x") else unit and " pp"
    text = lambda v: f"{v:,}".replace("-", "−") + unit  # noqa: E731
    return f"Rounding: the rounded figures shown give {text(got)}; the unrounded amounts give {text(want)}."


def tidy(label):
    """Printed labels split across tags: "$ 35 and $ 37 , respectively" -> "$35 and $37, respectively"."""
    return re.sub(r"\s+([,.;)])", r"\1", re.sub(r"([$(])\s+", r"\1", label or ""))


def gap(kind, reason, label, text, step, **more):
    return {"category": "gap", "kind": kind, "reason": reason, "label": label, "text": text, "next": step, **more}


class Filing:
    """The filing page: finds the tagged amount behind a link."""
    def __init__(self, html):
        self.html = html
        self.statements = Statements(html)
        self.at = {}
        for tag in re.finditer(r"<ix:nonFraction\b([^>]*)>", html, re.I):
            if found := re.search(r"\bid=[\"']([^\"']+)", tag[1]):
                self.at.setdefault(found[1], []).append((tag[1], tag.start(), tag.end()))

    def amount(self, anchor):
        """The USD amount with this link, or None. `tagged` carries the sign of the tag, `printed` the sign on the page."""
        if len(self.at.get(anchor) or []) != 1:
            return None
        attributes, before, start = self.at[anchor][0]
        get = lambda name: (re.search(rf"\b{name}=[\"']([^\"']*)", attributes, re.I) or [None, ""])[1]
        shown = plain(self.html[start:self.html.lower().find("</ix:nonfraction", start)]).replace(",", "").replace(" ", "")
        context, reader = self.statements.reader.ctx.get(get("contextRef")) or {}, self.statements.reader
        if shown in {"—", "–", "-"} or "zero" in get("format").lower():
            shown = "0"
        if reader.units.get(get("unitRef")) != "USD" or context.get("dim") or not re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", shown):
            return None
        value = Decimal(shown).scaleb(int(get("scale") or 0))
        return {"tagged": -value if get("sign") == "-" else value, "end": context.get("end"),
                "printed": -value if plain(self.html[max(0, before - 300):before]).endswith("(") else value}


class Run:
    """One saved run. `values` holds only amounts that passed the fact rule."""
    def __init__(self, folder, report):
        self.folder, self.report = folder, report
        self.structured = read(folder / "structured.json") or {}
        self.prior, self.current = self.structured["dates"]
        self.url = report["filing"].get("source_url") or ""
        self.fallback = set(((read(folder / "statement-fallback.json") or {}).get("used") or {}))
        page = folder / f"{report['ticker']}.html"
        self.page = Filing(page.read_text(encoding="utf-8-sig", errors="replace")) if page.is_file() else None
        self.records = {p.stem: read(p) for p in sorted(folder.glob("Q_*.json"))}
        self.now = recheck(folder, report, self.records)      # what the current rules say about each passage the run accepted
        self.earlier_only = {i for r in self.records.values() for i in r.get("prior_period_excluded_evidence") or []}
        years = {(v or {}).get("period_end"): v.get("fiscal_year") for v in (report["fiscal_metadata"] or {}).values() if isinstance(v, dict)}
        self.year = lambda end: f"FY{years[end]}" if years.get(end) else end
        self.readings = {}                                  # (metric, end) -> {amount: [link, ...]}
        for fact in self.structured.get("validated_facts") or []:
            self._reading(fact["name"], fact["period_end"], fact["value"], fact.get("source_url"))
        for row in self.structured.get("rows") or []:
            if row["status"] == "Verified" and row["metric"] in ROW_METRICS:
                for end, value in row["values"].items():
                    self._reading(ROW_METRICS[row["metric"]], end, value["usd"], value.get("citation"))
        self.metric_at = {link: key for key, amounts in self.readings.items() for links in amounts.values() for link in links}
        shown = [t for rows in (self.page.statements.rows.values() if self.page else []) for r in rows for c in r["cells"]
                 for t in c["tags"] if t["unit"] == "USD" and t["number"]]
        digits = [max(0, -t["number"].scaleb(t["scale"] - 6).normalize().as_tuple().exponent) for t in shown]
        self.digits = min(3, max(digits, default=0))

    def _reading(self, metric, end, value, link):
        if link:
            self.readings.setdefault((metric, end), {}).setdefault(Decimal(str(value)), []).append(link)

    def show(self, value):
        return number(Decimal(value).scaleb(-6), self.digits)

    def on_page(self, link, value, end, metric=None):
        """The amount at this link on the filing page is the recorded one. A metric must carry the sign of its tag;
        other statement lines may carry the sign printed on the page."""
        found = self.page and self.page.amount((link or "").partition("#")[2])
        return bool(found) and found["end"] == end and value in ((found["tagged"],) if metric else (found["tagged"], found["printed"]))

    def line(self, link, kinds=("income", "balance", "flow")):
        anchor = (link or "").partition("#")[2]
        for kind in kinds:
            if anchor and self.page and (row := self.page.statements.find(kind, anchor)):
                return kind, row
        return None, None

    def fact(self, metric, end, value, link, label):
        kind, row = self.line(link)
        how = ("Table found by the fallback reader; amount verified by the engine" if kind in self.fallback
               else "Verified by the engine")
        name = METRICS[metric][0] if metric in METRICS else label
        return {"category": "fact", "metric": metric, "name": name, "printed_label": tidy((row or {}).get("label")) or label,
                "period": end, "value": str(value), "unit": "USD", "display": self.show(value), "link": link, "how": how,
                "statement": kind}

    def value(self, metric, end):
        """(fact, None) or (None, gap)."""
        name, statement = METRICS[metric][0], STATEMENTS[METRICS[metric][1]]
        amounts = self.readings.get((metric, end)) or {}
        good = {v: next((x for x in links if self.on_page(x, v, end, metric)), None) for v, links in amounts.items()}
        if len(amounts) == 1 and (link := next(iter(good.values()))):
            return self.fact(metric, end, next(iter(amounts)), link, name), None
        shown = [[f"Reading {i}", self.show(v), links[0]] for i, (v, links) in enumerate(amounts.items(), 1)]
        reason = "conflict" if len(amounts) > 1 else "not_on_page" if amounts else "not_verified"
        if not amounts:
            reason, shown = self.similar_line(metric, end)
        label, text, step = NUMBER_GAPS[reason]
        fill = {"name": name.lower() if metric != "net_income" else "net income (parent company share)", "statement": statement}
        return None, gap("number", reason, label, text.format(**fill), step.format(**fill), metric=metric, periods=[end], shown=shown)

    def similar_line(self, metric, end):
        """A line the company does print, when the metric itself has no verified amount. Decided by its concept, not its label."""
        rows = (self.page.statements.rows.get(METRICS[metric][1]) if self.page else None) or []
        for reason, concepts in (("definition_pending", UNDECIDED), ("different_definition", OTHER_MEASURE)):
            for row in rows:
                for cell in row["cells"]:
                    for tag in cell["tags"]:
                        if (tag["concept"].split(":")[-1] in concepts.get(metric, ()) and tag["end"] == end and tag["unit"] == "USD"
                                and tag["whole_company"] and tag["number"] is not None):
                            link = f"{self.url}#{tag['anchor']}" if tag["anchor"] else self.url
                            return reason, [[tidy(row["label"]), self.show(cell["amount"].scaleb(tag["scale"])), link]]
        return "not_verified", []


# ---- 1 facts

def facts(run, question, metrics, ends):
    """Engine findings that are printed amounts, then engine-verified amounts of the question's metrics.
    Returns facts, gaps, and the findings that are not printed amounts (changes, ratios, sums)."""
    out, gaps, derived, seen = [], [], [], set()
    for item in question["verified_findings"]:
        links, end = item.get("source_urls") or [], item.get("period")
        if item.get("unit") != "USD" or not isinstance(end, str) or len(links) != 1:
            derived.append(item)
            continue
        metric = (run.metric_at.get(links[0]) or (None, None))[0]
        value = Decimal(str(item["value"]))
        if metric and any(v != value for v in run.readings.get((metric, end)) or [value]):
            if metric not in metrics:                       # for the question's own metrics the loop below reports the conflict
                gaps.append({**run.value(metric, end)[1], "finding": item.get("metric_id")})
            continue
        if (metric or links[0], end) in seen:
            continue
        if run.on_page(links[0], value, end, metric):
            out.append({**run.fact(metric, end, value, links[0], item.get("label") or ""), "finding": item.get("metric_id")})
            seen.add((metric or links[0], end))
        elif metric not in metrics:
            label, text, step = NUMBER_GAPS["not_on_page"]
            gaps.append(gap("number", "not_on_page", label, text, step, metric=metric, periods=[end], finding=item.get("metric_id"),
                            shown=[[item.get("label") or "Amount", run.show(value), links[0]]]))
    for metric in metrics:
        for end in ends:
            if (metric, end) in seen:
                continue
            found, missing = run.value(metric, end)
            if found:
                out.append(found)
                continue
            same = next((g for g in gaps if g.get("metric") == metric and g["reason"] == missing["reason"]), None)
            if same:
                same["periods"].append(end)
                same["shown"] += missing["shown"]
            else:
                gaps.append(missing)
    return out, gaps, derived


# ---- 2 calculations

class Calculator:
    """Every input is a fact. Results are exact fractions; rounding happens only for display."""
    def __init__(self, run, known):
        self.run, self.items, self.gaps = run, [], []
        self.known = {(f["metric"], f["period"]): f for f in known if f["metric"]}

    def pair(self, metric):
        """Current and prior amount, or None where the amount is not a fact."""
        out = []
        for end in (self.run.current, self.run.prior):
            item = self.known.get((metric, end)) or self.run.value(metric, end)[0]
            if item:
                self.known[metric, end] = item
            out.append(Decimal(item["value"]) if item else None)
        return out

    def inputs(self, metrics):
        keys = [(m, e) for m in metrics for e in (self.run.current, self.run.prior)]
        return [{k: self.known[key][k] for k in ("name", "period", "display", "link")} for key in keys if key in self.known]

    def add(self, name, formula, current, prior, change, metrics, exact, **more):
        self.items.append({"category": "calculation", "kind": "figure", "name": name, "formula": formula, "current": current,
                           "prior": prior, "change": change, "inputs": self.inputs(metrics),
                           "exact": {k: str(v) for k, v in exact.items()}, "findings": [],
                           "rounding": rounding([current, "−" + prior.lstrip("+−") if not prior.startswith("−") else prior[1:]], change) if change and prior else None, **more})

    def missing(self, name, metrics):
        names = " and ".join(METRICS[m][0].lower() for m in metrics)
        self.gaps.append(gap("calculation", "missing_input", "Not calculated", f"{name} was not calculated because a verified amount is missing: {names}.", "Resolve the missing amount first."))

    def change(self, metric, metrics=None, name=None, values=None):
        current, prior = values or self.pair(metric)
        if current is None or prior is None:
            return
        delta = current - prior
        exact = {"USD": delta}
        growth = None
        if prior > 0:
            exact["%"] = Fraction(delta) / Fraction(prior) * 100
            growth = number(exact["%"], 1, True) + "%"
        self.add(f"Change in {name or METRICS[metric][0].lower()}", "current year − prior year", self.run.show(current), self.run.show(prior),
                 number(delta.scaleb(-6), self.run.digits, True), metrics or [metric], exact, growth=growth, unit="USD million")

    def ratio(self, name, formula, top, bottom, as_percent):
        a, b = self.pair(top), self.pair(bottom)
        absent = [m for m, pair in ((top, a), (bottom, b)) if None in pair]
        if absent:
            return self.missing(name, absent)
        if min(b) <= 0:
            self.gaps.append(gap("calculation", "denominator_not_positive", "Not calculated", f"{name} was not calculated because {METRICS[bottom][0].lower()} is not positive.", "Not applicable."))
            return None
        now, before = (Fraction(x) / Fraction(y) for x, y in zip(a, b))
        if as_percent:
            self.add(name, formula, percent(now, 2), percent(before, 2), number((now - before) * 100, 2, True) + " pp", [top, bottom],
                     {"percentage points": (now - before) * 100, f"%|{self.run.current}": now * 100, f"%|{self.run.prior}": before * 100})
        else:
            self.add(name, formula, number(now, 2) + "x", number(before, 2) + "x", number(now - before, 2, True) + "x", [top, bottom], {"x": now - before})

    def margin_effects(self):
        """Net margin = net income / revenue. Revenue is changed first, then net income; the two effects add up exactly. Changed in the
        other order they differ, so both are given (BC-88)."""
        income, sales = self.pair("net_income"), self.pair("revenue")
        if None in income + sales or min(sales) <= 0:
            return                                          # the ratio already reports what is missing
        (n1, n0), (r1, r0) = ([Fraction(x) for x in pair] for pair in (income, sales))
        total = (n1 / r1 - n0 / r0) * 100
        effects = {"net_income": (n1 / r1 - n0 / r1) * 100, "revenue": (n0 / r1 - n0 / r0) * 100}
        other = {"net_income": (n1 / r0 - n0 / r0) * 100, "revenue": (n1 / r1 - n1 / r0) * 100}
        show = lambda v: number(v, 2, True)  # noqa: E731
        rows = [{"metric": m, "name": METRICS[m][0], "change": number((pair[0] - pair[1]).scaleb(-6), self.run.digits, True), "effect": show(effects[m]),
                 "other_order": show(other[m]), "exact": str(effects[m]), "exact_other_order": str(other[m])} for m, pair in (("net_income", income), ("revenue", sales))]
        rows.sort(key=lambda x: -abs(effects[x["metric"]]))
        self.items.append({"category": "calculation", "kind": "effects", "name": "Net margin", "rows": rows, "total": show(total), "exact_total": str(total),
                           "rounding": rounding([x["effect"] for x in rows], show(total)), "inputs": self.inputs(["net_income", "revenue"])})

    def growth_gap(self):
        pairs = {m: self.pair(m) for m in ("inventory", "revenue")}
        absent = [m for m, pair in pairs.items() if None in pair]
        if absent:
            return self.missing("The growth gap between inventories and revenue", absent)
        if all(pair[1] > 0 for pair in pairs.values()):
            stock, sales = (Fraction(p[0] - p[1]) / Fraction(p[1]) for p in pairs.values())
            self.add("Inventory growth minus revenue growth", "inventory growth − revenue growth", percent(stock, 1, True), percent(sales, 1, True),
                     number((stock - sales) * 100, 2, True) + " pp", ["inventory", "revenue"], {"percentage points": (stock - sales) * 100},
                     columns=["Inventory growth", "Revenue growth", "Gap"])
        return None

    def split(self, metric, mode):
        pair, sales = self.pair(metric), self.pair("revenue") if mode == "margin" else None
        if None in pair or (sales and (None in sales or min(sales) <= 0)):
            return
        run, kind, name = self.run, METRICS[metric][1], METRICS[metric][0].lower()
        ends = (run.current, run.prior)
        row = lambda m: run.line(self.known[m, run.current]["link"], [kind])[1] if (m, run.current) in self.known else None
        stops = {"operating_income": ["revenue"], "net_income": ["operating_income", "revenue"]}.get(metric, [])
        for stop in stops:
            self.pair(stop)
        stop_rows = [r["row"] for r in map(row, stops) if r]
        result, reason = (split(run.page.statements, kind, row(metric), dict(zip(ends, pair)), stop_rows) if run.page
                          else (None, "statement_not_identified"))
        if result is None:
            self.gaps.append(gap("calculation", reason, "No breakdown", f"No breakdown of {name} is shown because {REFUSALS[reason]}.", "The notes to the statements may give details."))
            return
        unit, lines = Decimal(1).scaleb(result["scale"]), []
        for x in result["lines"]:
            now, before = x["current"] * unit, x["prior"] * unit
            if mode == "margin":
                if row("revenue") and x["row"] == row("revenue")["row"]:
                    continue
                shares = Fraction(now) / Fraction(sales[0]), Fraction(before) / Fraction(sales[1])
                shown, effect = [percent(s, 2) for s in shares], x["sign"] * (shares[0] - shares[1]) * 100
                text = number(effect, 2, True)
            elif mode == "level":
                shown, effect = [run.show(now), run.show(before)], x["sign"] * Fraction(now) / Fraction(pair[0])
                text = percent(effect)
            else:
                shown, effect = [run.show(now), run.show(before)], x["sign"] * (now - before)
                text = number(effect.scaleb(-6), run.digits, True)
            lines.append({"label": tidy(x["label"]), "link": f"{run.url}#{x['anchor']}" if x["anchor"] else run.url, "current": shown[0], "prior": shown[1],
                          "effect": text, "sign": x["sign"], "printed": [str(x["current"]), str(x["prior"])], "exact": effect})
        whole = {"margin": lambda: (Fraction(pair[0]) / Fraction(sales[0]) - Fraction(pair[1]) / Fraction(sales[1])) * 100,
                 "level": lambda: Fraction(1), "amount": lambda: pair[0] - pair[1]}[mode]()
        if sum(x["exact"] for x in lines) != whole:
            self.gaps.append(gap("calculation", "contributions_do_not_add_up", "No breakdown", f"No breakdown of {name} is shown because {REFUSALS['contributions_do_not_add_up']}.", "The notes to the statements may give details."))
            return
        lines.sort(key=lambda x: -abs(x["exact"]))
        keep = len(lines) if len(lines) <= 5 else 3
        rest = sum((x["exact"] for x in lines[keep:]), 0 * whole)
        show = {"margin": lambda v: number(v, 2, True), "level": percent, "amount": lambda v: number(v.scaleb(-6), run.digits, True)}[mode]
        lines = [{**x, "exact": str(x["exact"])} for x in lines]
        effects, other = [x["effect"] for x in lines], [show(rest)] if len(lines) > keep else []
        self.items.append({"category": "calculation", "kind": "split", "mode": mode, "rounding": rounding(effects[:keep] + other, show(whole)),
                           "rest_rounding": rounding(effects[keep:], other[0]) if other else None, "metric": metric, "name": METRICS[metric][0], "statement": kind,
                           "lines": lines[:keep], "rest": lines[keep:], "rest_effect": show(rest) if len(lines) > keep else None,
                           "total": show(whole), "exact_total": str(whole), "stops_at_a_subtotal": result["stops_at_a_subtotal"],
                           "amounts": [run.show(p) for p in pair]})

    def record(self, derived):
        """Each calculated figure of the current report must be reproduced from facts; otherwise it is a gap."""
        for item in derived:
            value, unit, period = Decimal(str(item["value"])), item.get("unit"), item.get("period")
            keys = [unit, f"{unit}|{period}"] if isinstance(period, str) else [unit]
            links = set(item.get("source_urls") or [])
            owner = next((c for c in self.items if c["kind"] == "figure" and any(
                k in c["exact"] and abs(Fraction(c["exact"][k]) - Fraction(value)) <= Fraction(1, 10**12) * max(1, abs(Fraction(value))) for k in keys)
                and links <= {i["link"] for i in c["inputs"]}), None)
            if owner:
                owner["findings"].append(item.get("metric_id"))
            else:
                shown = self.run.show(value) + " USD million" if unit == "USD" else f"{number(value, 2)} {unit or ''}".strip()
                self.gaps.append(gap("calculation", "not_reproduced", "Not reproduced", f"The engine recorded {item.get('label')}: {shown}. It could not be recalculated from verified amounts, so it is not used.", "Check the inputs in the filing.", finding=item.get("metric_id")))


def debt(run, calc, question, facts_out, gaps):
    """Carrying amount = current + non-current portion; then compare its change with issuance and repayment."""
    parts = ["current_long_term_debt", "noncurrent_long_term_debt"]
    pairs = [calc.pair(m) for m in parts]
    if any(None in p for p in pairs):
        return
    totals = [pairs[0][i] + pairs[1][i] for i in (0, 1)]
    calc.add("Long-term debt including the current portion", "current portion + non-current portion", run.show(totals[0]), run.show(totals[1]), "", parts,
             {f"USD|{run.current}": totals[0], f"USD|{run.prior}": totals[1]}, unit="USD million")
    calc.change(None, parts, "long-term debt including the current portion", totals)
    record = question["structured_reconciliation"].get("debt_reconciliation") or {}
    flows = []
    for key, name in (("issuance_usd", "Debt issued (cash)"), ("repayment_usd", "Debt repaid (cash)")):
        value = Decimal(str(record[key])) if record.get(key) is not None else None
        link = next((e["source_url"] for e in record.get("evidence") or [] if value is not None and run.on_page(e.get("source_url"), value, run.current)), None)
        if link:
            flows.append({**run.fact(None, run.current, value, link, name), "name": name})
    facts_out += flows
    if record.get("residual_usd") is None:
        return
    residual = Decimal(str(record["residual_usd"]))
    if len(flows) == 2 and totals[0] - totals[1] - Decimal(flows[0]["value"]) + Decimal(flows[1]["value"]) == residual:
        calc.add("Change in debt not matched by cash flows", "change in debt − (debt issued − debt repaid)", run.show(residual), "", "", parts, {"residual": residual}, unit="USD million")
        calc.items[-1]["inputs"] += [{k: f[k] for k in ("name", "period", "display", "link")} for f in flows]
    if residual:
        gaps.append(gap("number", "unmatched_difference", "Unmatched difference", f"USD {run.show(residual)} million of the change in debt is not matched by debt issued and repaid.", "Check non-cash changes in the debt note.", shown=[], periods=[run.current]))


def reconciliation(run, calc, question, gaps):
    """Net income plus the listed items must equal operating cash flow."""
    record = question["structured_reconciliation"].get("reconciliation") or {}
    rows = record.get("rows") or []
    if record.get("status") != "verified" or len(rows) < 3:
        gaps.append(gap("number", "not_verified", "Reconciliation not verified", "The engine did not verify the reconciliation from net income to operating cash flow.", "Check the cash flow statement in the filing.", shown=[], periods=[run.current]))
        return
    values = [Decimal(str(r["value"])) for r in rows]
    if sum(values[:-1]) == values[-1] and all(run.on_page(r.get("source_url"), v, r["period_end"]) for r, v in zip(rows, values)):
        calc.items.append({"category": "calculation", "kind": "figure", "name": "Net income plus the listed items", "formula": f"{rows[0]['label']} + {len(rows) - 2} items",
                           "current": run.show(sum(values[:-1])), "prior": "", "change": "", "unit": "USD million", "exact": {"USD": str(values[-1])}, "findings": [], "rounding": None,
                           "inputs": [{"name": r["label"], "period": r["period_end"], "display": run.show(v), "link": r["source_url"]} for r, v in zip(rows, values)],
                           "note": f"Equals {rows[-1]['label']} as printed."})
    else:
        gaps.append(gap("number", "conflict", "Items do not add up", "The listed items do not add up to operating cash flow as printed.", "Compare the items with the filing.", shown=[], periods=[run.current]))


def calculations(run, question, facts_out, derived, gaps):
    qid = question["question_id"]
    metrics, _, plan = QUESTIONS.get(qid, ([], None, None))
    calc = Calculator(run, facts_out)
    if qid == "Q_OPM_001":
        calc.ratio("Operating margin", "operating income ÷ revenue", "operating_income", "revenue", True)
    if qid == "Q_NPM_001":
        calc.ratio("Net margin", "net income (parent company share) ÷ revenue", "net_income", "revenue", True)
        calc.margin_effects()
    if qid == "Q_DEBT_001":
        debt(run, calc, question, facts_out, gaps)
    elif qid == "Q_OCF_003":
        reconciliation(run, calc, question, gaps)
    else:
        for metric in metrics:
            calc.change(metric)
    if qid == "Q_NET_001":
        calc.ratio("Net margin", "net income (parent company share) ÷ revenue", "net_income", "revenue", True)
    if qid == "Q_OCF_001":
        calc.ratio("Operating cash flow to net income", "operating cash flow ÷ net income (parent company share)", "operating_cash_flow", "net_income", False)
    if qid == "Q_INT_001":
        calc.ratio("Interest coverage", "operating income ÷ interest expense", "operating_income", "interest_expense", False)
    if qid in ("Q_CA_001", "Q_CL_001", "Q_CA_002", "Q_CL_002"):
        calc.ratio("Current ratio", "current assets ÷ current liabilities", "current_assets", "current_liabilities", False)
    if qid == "Q_INV_001":
        calc.growth_gap()
    if plan:
        calc.split(*plan)
    calc.record(derived)
    return calc.items, calc.gaps


# ---- 3 explanations and 4 passages
# A saved authorization is used only if the current rules confirm it. Whether an accepted passage gives a reason is a question of
# meaning: only the second model review answers it (its field "support"). The first review's field "role" says how relevant a passage
# is, not that it gives a reason, so without the second review the reason stays unconfirmed. No list of causal words is used.

letters = lambda s: re.sub(r"\W+", "", s or "").lower()  # noqa: E731


def claims(run, qid, identity):
    """What the second review said about one passage: (claims that confirm a reason, name of the measure asked about)."""
    record = run.records.get(qid) or {}
    review, candidates = (record.get("sol") or {}).get("parsed") or {}, record.get("candidates") or []
    mine = [c for c in review.get("claims") or [] if type(c.get("index")) is int and 0 < c["index"] <= len(candidates) and candidates[c["index"] - 1].get("id") == identity]
    return [c for c in mine if c.get("support") in ("direct", "partial") and c.get("period_matches") is True and c.get("basis") not in (None, "unknown")], review.get("target_basis")


def decided_now(run, qid, identity):
    """The current rules on a passage the run accepted: (role or None, reason if rejected, accepted quotes)."""
    answer = run.now.get(qid) or {"error": "it was not checked", "passages": {}}
    rows = answer["passages"].get(identity) or []
    good = [r for r in rows if r["role"]]
    if answer["error"] or not rows:
        return None, "not_rechecked", []
    if not good:
        return None, rows[0]["reason"], []
    return "direct" if any(r["role"] == "direct" for r in good) else "partial", None, [r["quote"] for r in good]


def accepted_for_inputs(qid, record):
    """The saved review was asked for the inputs of the measure too. Without a saved requirement text the same is assumed."""
    asked = [e.get("description") for e in (record.get("mini_input") or {}).get("required_evidence") or [] if e.get("requirement_id") == "R2"]
    return qid in ACCEPTS_INPUTS and asked in ([], [None], [ACCEPTS_INPUTS[qid]])


def own_claims(run, qid, identity):
    """The claims that explain the measure the question asks for. BC-90: with S3_MEASURE_CHECK=on the rules have compared the names, so an
    accepted quote is about that measure; otherwise the two texts of the model must be equal."""
    found, target = claims(run, qid, identity)
    if measure_check.applies(qid):
        accepted_quotes = decided_now(run, qid, identity)[2]
        return [c for c in found if c["quote"] in accepted_quotes]
    return [c for c in found if c["basis"] == target]


def strength(run, qid, identity):
    """(supported | partial | related | cause_open, the measure explained if it is another one)."""
    role, _, _ = decided_now(run, qid, identity)
    found, _ = claims(run, qid, identity)
    own = own_claims(run, qid, identity)
    if not found or not role:
        return "cause_open", None
    if not own:
        return "related", found[0]["basis"].replace("_", " ")
    if role == "direct" and any(c["support"] == "direct" for c in own):
        return "supported", None
    text = letters(" ".join(c["quote"] for c in own))
    for other in run.records:                               # the same words, fully confirmed for another measure in the same run
        subject = QUESTIONS.get(other, (0, None))[1]
        if other == qid or not subject or subject == QUESTIONS[qid][1]:
            continue
        full = [letters(c["quote"]) for c in own_claims(run, other, identity) if c["support"] == "direct"]
        if decided_now(run, other, identity)[0] == "direct" and any(x in text or text in x for x in full):
            return "related", subject
    return "partial", None


def passages(run, question, record, subject, similar, on_page):
    """(explanations, passage gaps, ids of background passages). Every nominated or rejected passage gets one place."""
    qid, candidates = question["question_id"], record.get("candidates") or []
    by_id = {c["id"]: c for c in candidates if c.get("id")}
    at = lambda i: candidates[i - 1].get("id") if type(i) is int and 0 < i <= len(candidates) else None
    found = {}

    def put(identity, kind, quotes, basis=None, **more):
        if identity and identity not in found:
            found[identity] = {"kind": kind, "quotes": [q for q in dict.fromkeys(quotes) if q], "basis": basis, "used": False, **more}

    def accepted(identity, quotes):
        """A passage the run used as an explanation: confirmed, or listed in block 4 with the reason."""
        role, reason, current = decided_now(run, qid, identity)
        if not role:
            return put(identity, REASONS.get(reason, "not_passed"), quotes, used=True, withdrawn=True)
        kind, other = strength(run, qid, identity)
        words = " ".join(quotes).lower()
        line = next((n for n in similar if n.lower() in words), None)          # the filing's own line name decides what is explained
        if line and kind in ("supported", "partial"):
            kind, other = "related", line
        if kind in ("supported", "partial") and accepted_for_inputs(qid, record):
            kind = "input"
        return put(identity, kind, [q for q in quotes if q in current] or quotes, used=True, other=other)

    authorized = {s["id"] for e in question["authorized_explanations"] for s in e["sources"]}
    earlier = set(record.get("prior_period_excluded_evidence") or [])
    scope = record.get("scope_authorization") or []
    for identity in dict.fromkeys(r.get("id") for r in scope):
        rows = [r for r in scope if r.get("id") == identity]
        allowed = [r.get("quote") for r in rows if r.get("role")]
        if identity in earlier:
            put(identity, "period", [by_id.get(identity, {}).get("text")])
        elif allowed and identity in authorized:
            accepted(identity, allowed)
        elif allowed:
            put(identity, "not_passed", allowed)
        else:
            codes = [REASONS.get(r["reason"], "not_passed") for r in rows if r.get("reason")] or ["scope"]
            put(identity, "scope" if "scope" in codes else codes[0], [r.get("quote") for r in rows])
    for identity in earlier:
        put(identity, "period", [by_id.get(identity, {}).get("text")])
    for identity, item in (record.get("candidate_evidence_pending_review") or {}).items():
        put(identity, "pending", [s.get("quote") for s in item.get("spans") or []])
    review = (record.get("sol") or {}).get("parsed") or {}
    for item in review.get("claims") or []:
        same = item.get("basis") == review.get("target_basis") and item.get("basis") not in (None, "unknown")
        if measure_check.applies(qid):
            same = measure_check.compare(qid, item.get("basis") or "", parent_confirmed=True)[0] == measure_check.MATCH
        put(at(item.get("index")), "not_passed" if item.get("support") != "none" else "no_reason" if same else "other_subject", [item.get("quote")], item.get("basis"))
    if record and "scope_authorization" not in record:      # an old run, made before the scope check existed
        for source in (s for e in question["authorized_explanations"] for s in e["sources"]):
            if source["id"] in by_id:
                accepted(source["id"], [source.get("text")])
    for item in ((record.get("mini") or {}).get("parsed") or {}).get("links") or []:
        other = item.get("source_basis") in {"operating_cash_flow_movement", "inventory_policy"} and qid == "Q_INV_001"
        put(at(item.get("evidence_index")), "background" if item.get("role") == "context" else "other_subject" if other else "unfinished" if record.get("evaluation_error") else "not_passed", [item.get("source_quote")], item.get("source_basis"))
    for card in question["evidence_cards"]:                 # whatever the current report shows also has a place here
        put(card["id"] or f"unidentified:{card['spans'][:1]}", {"Authorized": "not_passed", "Context Only": "background"}.get(card["state"], "not_passed"), card["spans"])
    decided = {r.get("id") for r in scope}
    explanations, gaps, background = [], [], []
    for identity, item in found.items():
        if identity in run.earlier_only and identity not in decided and item["kind"] != "pending":
            item["kind"] = "period"                         # a passage about an earlier year stays one in every question
        source = by_id.get(identity, {})
        text = source.get("text") or ""
        common = {"id": identity, "quotes": item["quotes"], "section": " → ".join(source.get("section_path") or []),
                  "link": source.get("source_url") or run.url, "verbatim": bool(item["quotes"]) and all(q in text for q in item["quotes"])}
        quoted = " ".join(item["quotes"]).lower()
        if item["kind"] == "background":
            background.append(common)
        elif item["kind"] in ("supported", "partial") and common["verbatim"] and subject:
            explanations.append({"category": "explanation", **common, "support": item["kind"], "subject": subject,
                                 "periods": f"{run.year(run.current)} compared with {run.year(run.prior)}"})
        else:
            reason = "not_passed" if item["kind"] in ("supported", "partial") else item["kind"]
            label, meaning, step = PASSAGE_GAPS[reason]
            fill = {"subject": subject or "this item", "other": item.get("other")}
            line = next((n for n in on_page if n.lower() in quoted[:len(n) + 40]), None) if reason in ("other_subject", "not_passed") else None
            gaps.append(gap("passage", reason, label, meaning.format(**fill),
                            f"Read the passage and check whether it explains the line “{line}”." if line else step.format(**fill), **common, names_line=line,
                            model_subject=item["basis"] if reason == "other_subject" and item["basis"] not in (None, "unknown") else None,
                            used_by_run=item["used"], history=(WITHDRAWN if item.get("withdrawn") else UNCONFIRMED) if item["used"] else None, explains=item.get("other")))
    explanations.sort(key=lambda e: e["support"] != "supported")
    order = list(PASSAGE_GAPS)
    gaps.sort(key=lambda g: (not g["used_by_run"], g["reason"] not in ("scope", "pending"), not g["names_line"], order.index(g["reason"])))
    return explanations, gaps, background


# ---- one question

def statuses(question, wanted, facts_out, gaps):
    first = next(((r.get("llm_evaluation") or {}).get("status") for r in question["requirements"] if r.get("requirement_id") == "R1"), None)
    if question["question_id"] in SECTIONS or not wanted:
        complete = bool(facts_out) and first == "supported"
        return "verified" if complete else "partly" if facts_out else "unavailable" if question["question_id"] in SECTIONS or question["question_id"] == "Q_OCF_003" else "not_applicable"
    have = {(f["metric"], f["period"]) for f in facts_out}
    if all(w in have for w in wanted):
        return "partly" if any(g["kind"] == "number" for g in gaps) else "verified"
    return "partly" if have & set(wanted) else "review" if any(g["kind"] == "number" and g["shown"] for g in gaps) else "unavailable"


def cause_status(question, record, subject, explanations, passages_out, gaps):
    second = next(((r.get("llm_evaluation") or {}).get("status") for r in question["requirements"] if r.get("requirement_id") == "R2"), None)
    if not subject:
        return "not_applicable"
    if not record or record.get("candidates") is None or record.get("evaluation_error"):     # a review that failed is not a search without a result
        gaps.append(gap("cause", "not_examined", "Not examined", "The search for a reason did not run or did not finish for this question, so it is unknown whether the filing gives one.", "Run the question again if needed."))
        return "not_examined"
    if explanations:
        if second == "supported" and explanations[0]["support"] == "supported":
            return "explained"
        gaps.append(gap("cause", "incomplete", "Explanation incomplete", f"The explanation in block 3 does not cover the whole change in {subject}.", "Check whether other reasons exist."))
        return "partly_explained"
    status = next((s for s, kinds in CAUSE_REASONS.items() if any(g["reason"] in kinds for g in passages_out)), "not_identified")
    useful = status != "not_identified" or any(g["reason"] == "not_passed" or g["names_line"] for g in passages_out)
    what = "a disclosure of" if question["question_id"] == "Q_INV_002" else "an explanation of the change in"
    gaps.append(gap("cause", status, "No sufficient explanation was identified", f"The system checked {len(record['candidates'])} candidate passages. None was confirmed as {what} {subject}. This does not mean that none exists.",
                    "Start with the passages listed below." if useful else "Read the related parts of Management's Discussion and Analysis."))
    return status


def arrange(run, subject, gaps):
    """Order and number the items of block 4. The numbers are what every reference points to."""
    rank = {"number": 0, "cause": 1, "passage": 2, "calculation": 3}
    for g in gaps:
        g["low"] = g["reason"] in LOW_PRIORITY and not g.get("names_line") or g["kind"] == "calculation" and g["reason"] not in ("missing_input", "not_reproduced")
    gaps.sort(key=lambda g: (g["low"], rank[g["kind"]]))
    for i, g in enumerate(gaps, 1):
        g["no"] = f"4.{i}"
        years = " and ".join(run.year(e) for e in g.get("periods") or [])
        if g["kind"] == "number":
            g["about"] = ", ".join(x for x in (METRICS[g["metric"]][0] if g.get("metric") in METRICS else "", years) if x)
        elif g["kind"] == "cause" and subject:
            g["about"] = f"{subject}, {run.year(run.current)} compared with {run.year(run.prior)}"
    for g in gaps:
        listed = [x for x in gaps if x["kind"] == "passage" and not x["low"]] if g["kind"] == "cause" and g["next"].startswith("Start with") else []
        g["see"] = items(listed) if listed else None


def absent(run, facts_out, metrics, gaps):
    """Every year a line of block 1 lacks: [line, year, state, number of the item in block 4]. "Not requested" needs no item."""
    have, out = {}, []
    for f in facts_out:
        have.setdefault(f["metric"] or f["name"], set()).add(f["period"])
    for line, years in have.items():
        for end in (e for e in (run.current, run.prior) if e not in years):
            item = next((g for g in gaps if g["kind"] == "number" and g.get("metric") == line and end in g["periods"]), None)
            out.append([line, end, CELL_STATES.get(item["reason"], "Not verified") if item else "Not verified" if line in metrics else "Not requested", item and item["no"]])
    return out


def summary(run, metrics, facts_out, calcs, explanations, gaps, cause):
    """Built only from the items above, so it cannot say anything they do not say."""
    out = []
    named = dict.fromkeys(f["metric"] for f in facts_out if f["metric"])
    for metric in [m for m in named if m in metrics] or named:      # the measures asked about; other lines are in block 1
        both = {f["period"]: f for f in facts_out if f["metric"] == metric}
        if run.current in both and run.prior in both:
            out.append(["fact", f"{both[run.current]['name']}: USD {both[run.current]['display']} million in {run.year(run.current)}, USD {both[run.prior]['display']} million in {run.year(run.prior)}."])
        elif run.current in both:
            out.append(["fact", f"{both[run.current]['name']}: USD {both[run.current]['display']} million in {run.year(run.current)}."])
    if not out and facts_out:
        out.append(["fact", f"{len(facts_out)} verified amounts."])
    figures = [c for c in calcs if c["kind"] == "figure"]
    for item in figures[:1 if not figures or figures[0]["change"] else 2]:       # a total without a change is followed by its change
        if item.get("unit"):
            rate = f" ({item['growth']})" if item.get("growth") else ""
            out.append(["calculation", f"{item['name']}: USD {item['change'] or item['current']} million{rate}."])
        else:
            out.append(["calculation", f"{item['name']}: {item['prior']} to {item['current']}, {item['change']}."])
    for item in (c for c in calcs if c["kind"] == "effects"):
        out.append(["calculation", f"Arithmetic effect on {item['name'].lower()}: " + ", ".join(f"{x['name'].lower()} {x['effect']} pp" for x in item["rows"]) + "."])
    for item in (c for c in calcs if c["kind"] == "split"):
        if item["mode"] == "level":
            out.append(["calculation", "Largest lines: " + ", ".join(f"{x['label']} ({x['effect']})" for x in item["lines"][:2]) + "."])
        elif item["statement"] != "flow":                   # adjustments of the cash flow statement are easily misread as sources of cash
            unit = " pp" if item["mode"] == "margin" else " USD million"
            moving = [x for x in item["lines"] + item["rest"] if Fraction(x["exact"])]
            against = next((x for x in moving if (Fraction(x["exact"]) > 0) is not (Fraction(moving[0]["exact"]) > 0)), None)
            pair = moving[:1] + ([against] if against else moving[1:2])         # the largest, and the largest in the other direction if there is one
            out.append(["calculation", "Largest arithmetic contributions: " + ", ".join(f"{x['label']} ({x['effect']}{unit})" for x in pair) + "."])
    if explanations:
        first, more = explanations[0], len(explanations) - 1
        label = {"supported": "Supported explanation", "partial": "Partial explanation"}[first["support"]]
        out.append(["explanation", f"{label}, in the company's own words: “{' […] '.join(first['quotes'])}”" + (f" {more} more in block 3." if more else "")])
    numbers = [g for g in gaps if g["kind"] == "number"]
    if numbers:
        names = dict.fromkeys(f"{METRICS[g['metric']][0] if g.get('metric') in METRICS else 'Amounts'}: {g['label'].lower()}" for g in numbers)
        out.append(["gap", "; ".join(names) + f". See {items(numbers)}."])
    if cause in CAUSE_TEXT:
        kinds = CAUSE_REASONS.get(cause, ())
        listed = [g for g in gaps if g["kind"] == "passage" and g["reason"] in kinds] or [g for g in gaps if g["kind"] == "cause"]
        out.append(["gap", CAUSE_TEXT[cause].format(n=len(listed)) + f" See {items(listed)}."])
    return out


def related_explanations(questions):
    """BC-88: for the net margin question, what the same run confirmed about related numbers. Called when all questions are done; it only
    refers to their results: "explained" with the passages, "not_confirmed", "not_examined", or "not_in_this_run"."""
    done = {q["question_id"]: q for q in questions}
    for q in questions:
        out = []
        for qid in RELATED_QUESTIONS.get(q["question_id"], ()):
            other = done.get(qid)
            state = "not_in_this_run" if other is None else "explained" if other["explanations"] else "not_examined" if other["cause"] == "not_examined" else "not_confirmed"
            out.append({"question_id": qid, "subject": QUESTIONS[qid][1], "state": state, "explanations": copy.deepcopy(other["explanations"]) if other else []})
        if not out:
            continue
        q["related_explanations"] = out
        names = [x["subject"] for x in out if x["state"] == "explained"]
        if names:
            at = next((i for i, (kind, _) in enumerate(q["summary"]) if kind == "gap"), len(q["summary"]))
            listed = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
            q["summary"].insert(at, ["explanation", f"For related numbers, not for {QUESTIONS[q['question_id']][1]} itself: block 3 quotes the company's explanation of {listed}."])
        shown = {e["id"]: x["subject"] for x in out for e in x["explanations"]}
        for g in q["gaps"]:
            if g["kind"] == "passage" and g["id"] in shown:
                g["next"], g["see"] = f"None. Block 3 shows this passage as an explanation of {shown[g['id']]}.", None


def items(gaps):
    """"item 4.2", "items 4.2 and 4.4" or, for neighbours, "items 4.2 to 4.4"."""
    numbers = [g["no"] for g in gaps]
    places = [int(n.split(".")[1]) for n in numbers]
    if len(numbers) == 1:
        return "item " + numbers[0]
    if len(numbers) > 2 and places == list(range(places[0], places[0] + len(places))):
        return f"items {numbers[0]} to {numbers[-1]}"
    return "items " + ", ".join(numbers[:-1]) + " and " + numbers[-1]


def sections_not_verified(run, qid):
    rows = [r for r in run.structured.get("rows") or [] if r.get("section") == SECTIONS.get(qid) and r["status"] != "Verified"]
    if not rows:
        return []
    names = "; ".join(r["label"] or "unlabelled line" for r in rows)
    return [gap("number", "rows_not_verified", "Lines not verified", f"{len(rows)} line(s) of {SECTIONS[qid]} could not be verified: {names}. The list of lines may be incomplete.", "Check these lines in the filing.", shown=[], periods=[run.current])]


def model_text(question):
    out = [["Model wording of the explanation", e["claim"].get("claim")] for e in question["authorized_explanations"]]
    limits = question["limitations_follow_up"]
    out += [["Model statement without an authorized source", str(c.get("claim"))] for c in limits["untraceable_saved_claims"]]
    out += [["Follow-up question from the model", str(x)] for x in limits["open_questions"]]
    out += [[f"{(phase == 'mini' and question.get('model_label')) or phase.upper()} review", review["reason"]] for phase, review in question["model_review"].items() if review.get("reason")]
    return [x for x in out if x[1]]


def recheck_record(run, question, record):
    """For the technical record: every passage the run used as an explanation, and what the current rules say about it."""
    qid = question["question_id"]
    out, error = [], (run.now.get(qid) or {}).get("error")
    for identity in used_as_explanation(question, record):
        role, reason, _ = decided_now(run, qid, identity)
        out.append([identity, "used", f"accepted ({role})" if role else f"not accepted ({reason})" + (f": {error}" if error else "")])
    return out


def present(run, question):
    qid = question["question_id"]
    record = run.records.get(qid) or {}
    metrics, subject, _ = QUESTIONS.get(qid, ([], "this item", None))
    ends = [run.current, run.prior]
    facts_out, gaps, derived = facts(run, question, metrics, ends)
    if qid in SECTIONS:
        gaps += sections_not_verified(run, qid)
    calcs, more = calculations(run, question, facts_out, derived, gaps)
    gaps += more
    similar = [s[0] for g in gaps if g["reason"] == "different_definition" for s in g["shown"]]
    lines = [x["label"] for c in calcs if c["kind"] == "split" for x in c["lines"] + c["rest"]] + [s[0] for g in gaps for s in g.get("shown") or []]
    lines += [f["printed_label"] for f in facts_out if len(metrics) > 1]
    on_page = sorted({x for x in lines if x and len(x) > 3}, key=len, reverse=True)
    explanations, waiting, background = passages(run, question, record, subject, similar, on_page)
    cause = cause_status(question, record, subject, explanations, waiting, gaps)
    gaps += waiting
    if question["limitations_follow_up"]["execution_error"]:
        gaps.append(gap("cause", "execution_error", "Run error", "The run recorded an error for this question, so the result may be incomplete.", "See the technical record."))
    numbers = statuses(question, [(m, e) for m in metrics for e in ends], facts_out, gaps)
    shown = {"question_id": qid, "question": question["question"], "numbers": numbers, "cause": cause, "summary": [],
             "facts": facts_out, "absent": [], "calculations": calcs, "explanations": explanations, "gaps": gaps,
             "record": {"report_status": question["display_status"], "candidates": len(record.get("candidates") or []), "background": background,
                        "recheck": recheck_record(run, question, record),
                        "requirements": [[r.get("requirement_id"), r.get("description"), (r.get("llm_evaluation") or {}).get("status"), (r.get("llm_evaluation") or {}).get("reason")] for r in question["requirements"]],
                        "execution_error": question["limitations_follow_up"]["execution_error"], "model_text": model_text(question)}}
    for kind, identity, label in missing_items(question, shown):        # nothing may disappear: unplaced items are listed for review
        gaps.append(gap("number" if kind == "number" else "passage", "unplaced", "Not classified", f"An item of the technical report was not classified: {label} ({identity}).", "See the technical record.",
                        shown=[], periods=[], id=identity, quotes=[], section="", link=run.url, verbatim=False, names_line=None, model_subject=None, finding=identity, used_by_run=False, history=None, explains=None))
    arrange(run, subject, gaps)
    shown["absent"] = absent(run, facts_out, metrics, gaps)
    shown["summary"] = summary(run, metrics, facts_out, calcs, explanations, gaps, cause)
    return shown


def missing_items(question, shown):
    """What the current report shows and the four categories do not. Must be empty."""
    places = {f.get("finding") for f in shown["facts"]} | {i for c in shown["calculations"] for i in c.get("findings") or []} | {g.get("finding") for g in shown["gaps"]}
    amounts = {(f["period"], Decimal(f["value"])) for f in shown["facts"]}
    conflict = {(p, s[1]) for g in shown["gaps"] if g["reason"] in ("conflict", "not_on_page") for p in g["periods"] for s in g["shown"]}
    lost = []
    for item in question["verified_findings"]:
        value, period = Decimal(str(item["value"])), item.get("period")
        text = number(value.scaleb(-6), 3).rstrip("0").rstrip(".") if item.get("unit") == "USD" else None
        kept = item.get("metric_id") in places or (isinstance(period, str) and ((period, value) in amounts or any(p == period and s.rstrip("0").rstrip(".") == text or s == text for p, s in conflict)))
        if not kept:
            lost.append(["number", item.get("metric_id"), item.get("label")])
    have = {x["id"] for x in shown["explanations"] + shown["record"]["background"]} | {g["id"] for g in shown["gaps"] if g["kind"] == "passage"}
    lost += [["passage", c["id"], c["state"]] for c in question["evidence_cards"] if c["id"] and c["id"] not in have]
    links = {f["link"] for f in shown["facts"]} | {i["link"] for c in shown["calculations"] for i in c.get("inputs") or []}
    known = {i for f in question["verified_findings"] for i in f.get("evidence_ids") or []}
    for source in (s for e in question["authorized_explanations"] for s in e["sources"]):     # explanations may also cite table amounts
        if source["id"] not in have and source["id"] not in known and source.get("source_url") not in links:
            lost.append(["number", source["id"], (source.get("text") or "").split("|")[0].strip()])
    return lost


def build(folder, report=None):
    folder = Path(folder)
    saved = folder / "composer/investigation-report.json"
    report = report or read(saved) or compose_run(folder)
    run = Run(folder, report)
    questions = [present(run, question) for question in report["questions"]]
    related_explanations(questions)
    return {"presentation_version": VERSION, "rule_files": rule_files(), "ticker": report["ticker"], "filing": report["filing"], "current": run.current, "prior": run.prior,
            "years": {e: run.year(e) for e in (run.current, run.prior)}, "tables_from_fallback": sorted(run.fallback),
            "report_sha256": hashlib.sha256(saved.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if saved.is_file() else None,
            "questions": questions}


def dumps(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def enabled():
    """Only the exact value "four" turns the four-category report on."""
    return os.getenv(SWITCH, "").strip().lower() == "four"


def write_after_report(folder, script=__file__, timeout=TIMEOUT_SECONDS):
    """Called by the workflow after the report is saved. Runs in its own process: a failure or a hang never affects the run;
    without the file the current report view is shown."""
    if not enabled():
        return None
    try:
        plain_environment = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}     # no model call, so no key
        done = subprocess.run([sys.executable, str(script), str(folder)], capture_output=True, timeout=timeout, env=plain_environment,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        state = "written" if done.returncode == 0 else "failed"
    except (OSError, subprocess.TimeoutExpired) as error:
        state = f"failed ({type(error).__name__})"
    print("Four-category report:", state, flush=True)
    return state


def main(folder):
    target = Path(folder) / FILE
    data = dumps(build(folder)).encode("utf-8")
    temporary = target.with_suffix(".tmp")
    temporary.write_bytes(data)
    temporary.replace(target)


if __name__ == "__main__":
    main(sys.argv[1])
