"""Build the held-out SHW and VZ reference cases from the saved FY2025 10-K originals only.

No Agent run, model or embedding call. The parser is used only to give passages the same
IDs the system will cite. Values come from the statement iXBRL tags named below; every tag
is checked for CIK, period, unit, concept, sign and row. Output is written once and never
overwritten.
"""

import hashlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app  # noqa: E402

# (metric, concepts, prior tag, current tag); None = not reported on the face of the statements.
FACTS = {
    "SHW": [
        ("revenue", {"RevenueFromContractWithCustomerExcludingAssessedTax"}, "f-55", "f-54"),
        ("operating_income", None, None, None),
        ("net_income", {"NetIncomeLoss"}, "f-94", "f-93"),
        ("operating_cash_flow", {"NetCashProvidedByUsedInOperatingActivities"}, "f-327", "f-326"),
        ("current_assets", {"AssetsCurrent"}, "f-164", "f-163"),
        ("current_liabilities", {"LiabilitiesCurrent"}, "f-206", "f-205"),
        ("accounts_receivable", {"AccountsReceivableNetCurrent"}, "f-155", "f-154"),
        ("inventory", {"InventoryNet"}, "f-158", "f-157"),
        ("current_long_term_debt", {"LongTermDebtCurrent"}, "f-197", "f-196"),
        ("noncurrent_long_term_debt", {"LongTermDebtNoncurrent"}, "f-209", "f-208"),
    ],
    "VZ": [
        ("revenue", {"Revenues"}, "f-160", "f-159"),
        ("operating_income", {"OperatingIncomeLoss"}, "f-181", "f-180"),
        ("net_income", {"NetIncomeLoss"}, "f-205", "f-204"),
        ("consolidated_net_income_incl_nci", {"ProfitLoss"}, "f-199", "f-198"),
        ("operating_cash_flow", {"NetCashProvidedByUsedInOperatingActivities"}, "f-399", "f-398"),
        ("current_assets", {"AssetsCurrent"}, "f-283", "f-282"),
        ("current_liabilities", {"LiabilitiesCurrent"}, "f-313", "f-312"),
        ("accounts_receivable", {"AccountsNotesAndLoansReceivableNetCurrent"}, "f-277", "f-276"),
        ("inventory", {"InventoryNet"}, "f-279", "f-278"),
        ("current_long_term_debt", {"LongTermDebtCurrent"}, "f-305", "f-304"),
        ("noncurrent_long_term_debt", {"LongTermDebtAndCapitalLeaseObligations"}, "f-315", "f-314"),
    ],
}
BALANCE = {"current_assets", "current_liabilities", "accounts_receivable", "inventory",
           "current_long_term_debt", "noncurrent_long_term_debt"}

# question -> [(unique fragment, label, reason)]
EVIDENCE = {
    "SHW": {
        "Q_REV_001": [
            ("Consolidated Net sales for 2025 increased 2.1% primarily due to higher Net sales in the Paint Stores and Consumer Brands Groups",
             "Direct", "Company-wide net sales change and the two groups management names as its drivers."),
            ("Net sales in the Paint Stores Group increased 3.2%", "Reject as consolidated",
             "The 3.2% growth and the price and volume effects apply to the Paint Stores Group only."),
            ("which contributed $164.5 million, or 5.3%", "Partial",
             "The $164.5 million Suvinil contribution is a stated contributor; the 1.9%, 5.3% and 1.1% rates apply to the Consumer Brands Group and must not be presented as consolidated rates."),
        ],
        "Q_AR_001": [
            ("primarily due to an increase in Accounts receivable, net of $402.4 million", "Reject as receivables cause",
             "Quantifies the receivables increase as a driver of current assets; it does not say why receivables rose."),
            ("Accounts receivable days outstanding was 62 days in 2025 and 58 days in 2024", "Context only",
             "Receivables as a percent of sales and days outstanding describe the change; no cause is given."),
        ],
    },
    "VZ": {
        "Q_REV_001": [
            ("Consolidated operating revenues increased during 2025 compared to 2024 primarily due to revenue increases in our Consumer segment",
             "Direct", "Company-wide revenue change with its driver (Consumer) and offset (Business)."),
            ("The Consumer segment's operating revenues for the year ended December 31, 2025 totaled $106.8 billion", "Reject as consolidated",
             "The $3.9 billion and 3.8% increase belong to the Consumer segment."),
            ("an increase of $775 million in postpaid revenue", "Reject as consolidated",
             "Consumer wireless service revenue driver; not a consolidated revenue explanation on its own."),
        ],
        "Q_NET_001": [
            ("The changes in Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA in the table above during 2025 compared to 2024",
             "Partial",
             "Management attributes the change to the revenue and operating-expense factors described earlier. Consolidated Net Income includes noncontrolling interests, so it is not the attributable-to-Verizon figure, and the factors are not quantified."),
            ("net pension and postretirement benefits remeasurement loss of $453 million", "Reject as net income cause",
             "Explains other income (expense), net; management does not name it as a net income driver."),
            ("The effective income tax rate is calculated by dividing the provision for income taxes by income before the provision for income taxes. The increase in the effective income tax rate",
             "Reject as net income cause",
             "Explains the tax rate change; management does not name it as a net income driver."),
        ],
    },
}


def values(ticker, entry, soup, contexts, prior_end, current_end, url):
    facts, value = [], {}
    for metric, concepts, *tags in FACTS[ticker]:
        if concepts is None:
            facts.append({"metric": metric, "status": "not_reported",
                          "note": "No operating income line on the consolidated statements of income."})
            continue
        for j, (tag_id, end) in enumerate(zip(tags, (prior_end, current_end))):
            tag = soup.find(id=tag_id)
            start, actual_end = contexts[tag["contextref"]]
            assert actual_end == end and app.structured.concept(tag) in concepts, (ticker, metric, tag_id)
            assert bool(start) == (metric not in BALANCE), (ticker, metric)
            unit = soup.find("xbrli:unit", id=tag["unitref"])
            assert [app.structured.normalized(m).lower() for m in unit.find_all("xbrli:measure")] == ["iso4217:usd"]
            assert tag.get("sign") in (None, "+")
            amount = D(app.structured.normalized(tag).replace(",", "")) * D(10) ** int(tag["scale"])
            value[metric, j] = amount
            facts.append({"metric": metric, "source": url + "#" + tag["id"], "concept": tag["name"],
                          "start": start, "end": end, "usd": str(amount),
                          "row_label": app.structured.normalized(tag.find_parent("tr").find(["td", "th"]))})
    return facts, value


def signals(v):
    """The thirteen screening rules applied to statement values; None means an input is not reported."""
    g = lambda m: (v.get((m, 0)), v.get((m, 1)))  # noqa: E731
    rev, op, net, ocf = g("revenue"), g("operating_income"), g("net_income"), g("operating_cash_flow")
    ca, cl, ar, inv = g("current_assets"), g("current_liabilities"), g("accounts_receivable"), g("inventory")
    debt = tuple(v[("current_long_term_debt", j)] + v[("noncurrent_long_term_debt", j)] for j in (0, 1))
    growth = lambda x: x[1] / x[0] - 1  # noqa: E731
    out = {}
    if None in op:
        out["operating_margin_deterioration"] = {"trigger": None, "missing": "operating_income"}
        out["revenue_profit_divergence"] = {"trigger": None, "missing": "operating_income",
                                            "note": "Revenue rose and net income fell; the rule needs all three inputs."}
        out["interest_coverage"] = {"trigger": None, "missing": "operating_income"}
    else:
        d = op[1] / rev[1] - op[0] / rev[0]
        out["operating_margin_deterioration"] = {"value": str(d), "threshold": "<= -0.02", "trigger": d <= D("-.02")}
        out["revenue_profit_divergence"] = {"trigger": rev[1] > rev[0] and (op[1] < op[0] or net[1] < net[0]),
                                            "operating_income_fell": op[1] < op[0], "net_income_fell": net[1] < net[0]}
    d = net[1] / rev[1] - net[0] / rev[0]
    out["net_margin_deterioration"] = {"value": str(d), "threshold": "<= -0.02", "trigger": d <= D("-.02")}
    ratio = (ocf[0] / net[0], ocf[1] / net[1])
    out["weak_cash_conversion"] = {"value": str(ratio[1]), "threshold": "< 0.8", "trigger": ratio[1] < D(".8")}
    out["cash_conversion_deterioration"] = {"value": str(ratio[1] - ratio[0]), "threshold": "<= -0.25",
                                            "trigger": ratio[1] - ratio[0] <= D("-.25")}
    out["income_cash_flow_divergence"] = {"trigger": net[1] > net[0] and ocf[1] < ocf[0]}
    for name, x in (("receivables_outgrow_revenue", ar), ("inventory_outgrows_revenue", inv)):
        gap = growth(x) - growth(rev)
        out[name] = {"value": str(gap), "threshold": ">= 0.10", "trigger": gap >= D(".1")}
    cr = (ca[0] / cl[0], ca[1] / cl[1])
    out["low_current_ratio"] = {"value": str(cr[1]), "threshold": "< 1", "trigger": cr[1] < 1}
    out["current_ratio_deterioration"] = {"value": str(cr[1] - cr[0]), "threshold": "<= -0.15",
                                          "trigger": cr[1] - cr[0] <= D("-.15")}
    cfd = (ocf[0] / debt[0], ocf[1] / debt[1])
    rel = cfd[1] / cfd[0] - 1
    out["cash_flow_debt_deterioration"] = {"value": str(rel), "threshold": "relative <= -0.20", "trigger": rel <= D("-.2")}
    return out


def build(ticker, entry):
    target = entry["target"]
    raw = (HERE / "sources" / ticker / f"{ticker}.html").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == target["sha256"]
    cover = app.cover(raw, target["url"])
    assert cover["status"] == "verified" and cover["fiscal_year"] == 2025
    soup = BeautifulSoup(raw, "html.parser")
    assert {int(app.structured.normalized(n)) for n in soup.find_all(
        "ix:nonnumeric", attrs={"name": "dei:EntityCentralIndexKey"})} == {entry["cik"]}
    contexts = app.structured.read_contexts(soup, entry["cik"])
    prior_end = entry["prior"]["cover"]["period_end"]
    facts, value = values(ticker, entry, soup, contexts, prior_end, cover["period_end"], target["url"])
    sel = target["selected"]
    docs = app.paragraphs(raw.decode("utf-8-sig"), {"ticker": ticker, "accession": sel["accessionNumber"],
                                                    "filing_date": sel["filingDate"], "source_url": target["url"]})
    narrative = {}
    for qid, cases in EVIDENCE[ticker].items():
        rows = []
        for fragment, label, reason in cases:
            row, = [d for d in docs if fragment in d["text"]]
            rows.append({"passage_id": row["id"], "section_path": row["section_path"], "text": row["text"],
                         "fragment": fragment, "expected": label, "reason": reason})
        narrative[qid] = rows
    return {"fiscal_cover": cover, "facts": facts, "signals_from_statement_values": signals(value),
            "narrative_evidence": narrative, "passage_count": len(docs)}


def main():
    sources = json.loads((HERE / "sources.json").read_bytes())["companies"]
    cases = {t: build(t, e) for t, e in sources.items()}
    result = {"status": "source_checked_pending_project_developer_review", "benchmark": "held-out",
              "agent_runs_before_freeze": 0, "api_model_calls": 0,
              "sources": {t: {k: e[k] for k in ("cik", "title")} | {
                  "target": {k: e["target"][k] for k in ("url", "sha256")} | {"accession": e["target"]["selected"]["accessionNumber"]},
                  "prior": {k: e["prior"][k] for k in ("url", "sha256")} | {"accession": e["prior"]["selected"]["accessionNumber"]}}
                  for t, e in sources.items()},
              "cases": cases}
    text = json.dumps(result, indent=2, ensure_ascii=False, default=str) + "\n"
    with (HERE / "golden-provisional.json").open("x", encoding="utf-8") as out:
        out.write(text)
    for t, c in cases.items():
        print(t, len([f for f in c["facts"] if "usd" in f]), "facts;",
              {k: v["trigger"] for k, v in c["signals_from_statement_values"].items()})
        for q, rows in c["narrative_evidence"].items():
            print("  ", q, [(r["passage_id"][-5:], r["expected"]) for r in rows])


if __name__ == "__main__":
    main()
