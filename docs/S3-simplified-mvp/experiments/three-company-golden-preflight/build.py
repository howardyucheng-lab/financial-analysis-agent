"""Validate frozen SEC originals and build review-only S3 reference cases."""

import hashlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app

FACTS = {
    "MDLZ": ("f-76", "f-75", "f-97", "f-96", "f-127", "f-126", "f-386", "f-385",
             "f-174", "f-173", "f-206", "f-205"),
    "UNP": ("f-61", "f-60", "f-85", "f-84", "f-100", "f-99", "f-225", "f-224",
            "f-146", "f-145", "f-162", "f-161"),
    "ORCL": ("F_c313af40-6e87-4f37-8b20-05a9021b252e", "F_90a72277-205a-4f8c-b0fd-8fe66ce1036d",
             "F_67eb5d80-02df-4870-89ce-fb39665fd67a", "F_8341522d-21e1-434a-a2be-1199e09b0121",
             "F_3df7b739-e844-4128-b075-5e979a1c3cf9", "F_cf814fe9-1261-4bde-8b25-2c7d897a72f7",
             "F_6d3f6c1f-e352-4b78-9749-a2cbc9622e61", "F_abeb0a35-0921-404c-ad73-b5f69c7497c6",
             "F_dadde582-3a0d-4195-993e-72a129c759a7", "F_10f90a24-3400-4d0d-afe6-b3ac648e0a01",
             "F_ca5367ba-6f4a-44ef-b0cf-77e22d7ee069", "F_ec7d3d4b-f556-45f7-9fd4-af5aba1f1165"),
}
METRICS = [
    ("revenue", {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"}),
    ("operating_income", {"OperatingIncomeLoss"}), ("net_income", {"NetIncomeLoss"}),
    ("operating_cash_flow", {"NetCashProvidedByUsedInOperatingActivities"}),
    ("current_assets", {"AssetsCurrent"}), ("current_liabilities", {"LiabilitiesCurrent"}),
]
EVIDENCE = {
    "MDLZ": ("Q_REV_001",
             ("added incremental net revenues of $316 million", "Partial",
              "Evirth acquisition is one stated contributor, reported on a constant-currency basis."),
             ("net revenues increased $1,718 million (12.9%)", "Reject as consolidated",
              "The 12.9% growth and driver breakdown apply to Europe.")),
    "UNP": ("Q_OCF_001",
            ("due to timing of payments to taxing authorities and purchased tax credits", "Direct",
             "Management gives the year-over-year operating cash-flow reason."),
            ("primarily driven by higher capital investments and the purchase of short term investments",
             "Reject as operating cash flow", "This explains investing cash flow.")),
    "ORCL": ("Q_REV_001",
             ("Total revenues increased by $4.4 billion in reported currency", "Direct",
              "Company-wide reported-currency explanation, including cloud growth and two offsets."),
             ("total revenues increased by $4.8 billion in reported currency", "Reject as complete consolidated",
              "The excerpt explains the cloud-and-license component alone. A bounded partial explanation needs its consolidated link.")),
}


def check(ticker, filing):
    raw = (HERE / "sources" / f"{ticker}.html").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == filing["sha256"]
    cover = app.cover(raw, filing["url"])
    assert cover["status"] == "verified" and cover["fiscal_year"] == 2025 and cover["period_end"] == filing["current"]
    soup = BeautifulSoup(raw, "html.parser")
    assert {int(app.structured.normalized(n)) for n in soup.find_all(
        "ix:nonnumeric", attrs={"name": "dei:EntityCentralIndexKey"})} == {filing["cik"]}
    contexts = app.structured.read_contexts(soup, filing["cik"])
    facts, value = [], {}
    for i, (metric, names) in enumerate(METRICS):
        for j, end in enumerate((filing["prior"], filing["current"])):
            tag = soup.find(id=FACTS[ticker][i*2+j])
            start, actual_end = contexts[tag["contextref"]]
            assert actual_end == end and app.structured.concept(tag) in names
            assert bool(start) == (metric not in {"current_assets", "current_liabilities"})
            unit = soup.find("xbrli:unit", id=tag["unitref"])
            assert [app.structured.normalized(m).lower() for m in unit.find_all("xbrli:measure")] == ["iso4217:usd"]
            amount = D(app.structured.normalized(tag).replace(",", "")) * D(10) ** int(tag["scale"])
            assert tag.get("sign") in (None, "+")
            value[metric, j] = amount
            facts.append({"metric": metric, "source": filing["url"] + "#" + tag["id"],
                "concept": tag["name"], "start": start, "end": end, "usd": str(amount),
                "row_label": app.structured.normalized(tag.find_parent("tr").find(["td", "th"]))})
    rev, op, net, ocf, assets, liabilities = [tuple(value[m, j] for j in (0, 1)) for m, _ in METRICS]
    profit_margin_delta = op[1]/rev[1] - op[0]/rev[0]
    net_margin_delta = net[1]/rev[1] - net[0]/rev[0]
    current_ratio = assets[1]/liabilities[1]
    expected = {
        "operating_margin_deterioration": {"value": str(profit_margin_delta), "threshold": "<= -0.02",
                                           "trigger": profit_margin_delta <= D("-.02")},
        "net_margin_deterioration": {"value": str(net_margin_delta), "threshold": "<= -0.02",
                                     "trigger": net_margin_delta <= D("-.02")},
        "revenue_profit_divergence": {"threshold": "revenue rises and operating income or net income falls",
                                       "trigger": rev[1]>rev[0] and (op[1]<op[0] or net[1]<net[0])},
        "income_cash_flow_divergence": {"threshold": "net income rises and OCF falls",
                                        "trigger": net[1]>net[0] and ocf[1]<ocf[0]},
        "low_current_ratio": {"value": str(current_ratio), "threshold": "< 1", "trigger": current_ratio < 1},
    }
    question, *cases = EVIDENCE[ticker]
    docs = app.paragraphs(raw.decode("utf-8-sig"), {"ticker": ticker, "accession": filing["accession"],
                          "filing_date": filing["filed"], "source_url": filing["url"]})
    selected = []
    for fragment, label, reason in cases:
        matches = [d for d in docs if fragment.casefold() in d["text"].casefold()]
        if len(matches) > 1 and label == "Partial":
            matches = [d for d in matches if "Consolidated Results of Operations" in d["section_path"]]
        row, = matches
        selected.append({**row, "expected": label, "reason": reason})
    return {"facts": facts, "signals_conditional_on_accepted_facts": expected,
            "narrative_case": {"question_id": question, "evidence": selected}, "fiscal_cover": cover}


def main():
    manifest = json.loads((HERE / "filings.json").read_bytes())
    cases = {ticker: check(ticker, info) for ticker, info in manifest.items()}
    result = {"status": "source_checked_pending_project_developer_review", "model_input": False,
              "api_model_calls": 0, "filings": manifest, "cases": cases}
    with (HERE / "golden-provisional.json").open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, ensure_ascii=False)
        out.write("\n")
    for ticker, case in cases.items():
        print(ticker, len(case["facts"]), [(r["id"], r["expected"]) for r in case["narrative_case"]["evidence"]], flush=True)


if __name__ == "__main__":
    main()
