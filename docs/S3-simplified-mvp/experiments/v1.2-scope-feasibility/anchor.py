"""Feasibility probe: do amounts printed in a passage equal the company's own undimensioned iXBRL facts?
Diagnostic only, not a proposed rule. For one concept, up to three amounts are known: current, prior and change.
A printed amount matches when it equals the fact rounded to the printed precision."""
import json, re, sys, collections
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parent; PI = HERE.parent / "v1.2-parser-investigation"; sys.path.insert(0, str(PI))
import common as C
METRIC = {"Q_REV_001": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"],
          "Q_OPI_001": ["OperatingIncomeLoss"], "Q_NET_001": ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"],
          "Q_OCF_001": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
          "Q_INT_001": ["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt", "InterestIncomeExpenseNonoperatingNet", "InterestIncomeExpenseNet"], "Q_INV_001": ["InventoryNet"]}
LOCAL_AXIS = re.compile(r"Segment|ProductOrService|Geograph|LegalEntity|Consolidat|Counterparty|MajorCustomer", re.I)
UNIT = {"billion": 9, "million": 6}
AMOUNT = re.compile(r"\$\s?([\d,]+(?:\.\d+)?)(?:\s+(billion|million))?", re.I)
CAUSE = re.compile(r"\b(?:due|driven|attribut\w+|result(?:ed|ing)? (?:from|of)|because|reflect\w*|benefit\w*|impacted by|offset by|contribut\w+)\b", re.I)


def facts(html):
    ctx = {}
    for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:xbrli:)?context>", html, re.S | re.I):
        b = m[2]; dims = re.findall(r'dimension="([^"]+)"[^>]*>\s*([^<\s]+)', b)
        s, e, i = (re.search(rf"<(?:xbrli:)?{k}>\s*([\d-]+)", b, re.I) for k in ("startDate", "endDate", "instant"))
        end = (e or i)
        if end: ctx[m[1]] = (s and s[1], end[1], tuple(dims))
    out = collections.defaultdict(set)
    for m in re.finditer(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", html, re.S | re.I):
        at = dict((k.lower(), v) for k, v in re.findall(r'([\w:]+)="([^"]*)"', m[1])); c = ctx.get(at.get("contextref"))
        if not c: continue
        txt = re.sub(r"<[^>]+>|[,\s]", "", m[2])
        try: v = float(txt) * 10 ** int(at.get("scale", 0) or 0) * (-1 if at.get("sign") == "-" else 1)
        except ValueError: continue
        if c[0] and not 340 <= (date.fromisoformat(c[1]) - date.fromisoformat(c[0])).days <= 380: continue
        out[(at["name"].split(":")[-1], c[1], c[2])].add(v)
    return out


def periods(f):
    n = collections.Counter(k[1] for k, v in f.items() if not k[2] and k[0] in sum(METRIC.values(), []))
    ends = sorted(n, reverse=True); cur = next((e for e in ends if n[e] >= 2), None)
    prior = next((e for e in ends if e < cur and 350 <= (date.fromisoformat(cur) - date.fromisoformat(e)).days <= 380), None) if cur else None
    return cur, prior


def table(f, cur, prior, dimensioned=False):
    """{(concept, dims): {'cur','prior','change'}} for undimensioned facts, or for facts with dimensions."""
    out = {}
    for (c, e, d), v in f.items():
        if bool(d) != dimensioned or len(v) != 1 or e != cur or (d and not any(LOCAL_AXIS.search(a) for a, _ in d)): continue
        p = f.get((c, prior, d)); a = next(iter(v)); r = {"cur": a}
        if p and len(p) == 1: r.update(prior=next(iter(p)), change=a - next(iter(p)))
        out[(c, d)] = r
    return out


def amounts(text):
    """Printed dollar amounts as (value, half a unit of the last printed digit)."""
    out = []
    for m in AMOUNT.finditer(text):
        n = m[1].replace(",", ""); dec = len(n.split(".")[1]) if "." in n else 0; e = UNIT.get((m[2] or "million").lower())
        if float(n): out.append((float(n) * 10 ** e, 0.5 * 10 ** (e - dec) * 1.0001))
    return out


def hits(text, row):
    A = amounts(text)
    return sorted(k for k, v in row.items() if v and any(abs(abs(v) - a) <= tol for a, tol in A))


def probe(text, tab, dims, concepts=None):
    """Concepts whose amounts appear in the text, and whether the same amounts also fit a dimensioned fact."""
    r = {}
    for (c, d), row in tab.items():
        if concepts and c not in concepts: continue
        h = hits(text, row)
        if h: r[c] = h
    best = max(map(len, r.values()), default=0)
    clash = any(len(hits(text, row)) >= max(best, 1) for (c, d), row in dims.items() if c in (concepts or r)) if best else False
    return r, clash
