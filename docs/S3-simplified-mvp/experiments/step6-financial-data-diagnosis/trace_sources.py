"""Trace saved Company Facts and original iXBRL without altering the frozen runtime."""

import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app
from financial_analysis_agent.ingestion.sec import CONCEPTS, FinancialFact, SecCompanyFactsClient
from s3_reconciliation import standalone_interest_label

HOLDOUT = EX / "mvp-cross-company-holdout-preflight"
PLANS = {
    "PEP": {
        "operating_cash_flow": (("NetCashProvidedByUsedInFinancingActivities",),
                                ("f-232", "f-231", "f-295", "f-294")),
        "accounts_receivable": (("AccountsNotesAndLoansReceivableNetCurrent", "AccountsReceivableGrossCurrent"),
                               ("f-314", "f-313", "f-2572", "f-2571", "f-2574", "f-2573", "f-2590", "f-2589")),
        "current_long_term_debt": (("DebtCurrent", "LongTermDebt"),
                                   ("f-344", "f-343", "f-1983", "f-1982", "f-2024", "f-2023")),
        "interest_expense": ((), ("f-112", "f-111")),
    },
    "JNJ": {
        "revenue": (("RevenueFromContractWithCustomerExcludingAssessedTax",), ("f-161", "f-160")),
        "operating_income": (("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",),
                             ("f-191", "f-190")),
        "net_income": ((), ("f-203", "f-202", "f-346", "f-345")),
        "operating_cash_flow": ((), ("f-388", "f-387", "f-457", "f-456")),
        "interest_expense": (("InterestExpenseNonoperating", "InvestmentIncomeInterest"),
                             ("f-182", "f-181", "f-179", "f-178")),
        "current_long_term_debt": (("ShortTermBorrowings", "DebtCurrent", "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths"),
                                   ("f-109", "f-108", "f-1186", "f-1185", "f-1194", "f-1193", "f-1204")),
    },
}


def read(path):
    return json.loads(path.read_bytes())


def source_row(soup, tag, tables, contexts, filing_url):
    s = app.structured
    context_id = tag["contextref"]
    context = soup.find("xbrli:context", id=context_id)
    dimensions = [{"axis": member.get("dimension"), "member": s.normalized(member)}
                  for member in context.find_all(["xbrldi:explicitmember", "xbrldi:typedmember"])]
    row = tag.find_parent("tr")
    table = tag.find_parent("table")
    measures = soup.find("xbrli:unit", id=tag.get("unitref")).find_all("xbrli:measure")
    return {
        "label": s.normalized(row.find(["td", "th"])) if row else None,
        "concept": tag["name"], "display": s.normalized(tag), "scale": tag.get("scale"),
        "sign": tag.get("sign"), "context_id": context_id,
        "period": {local: s.normalized(node) for local in ("startdate", "enddate", "instant")
                   if (node := context.find(f"xbrli:{local}"))},
        "dimensions": dimensions, "runtime_accepts_context": context_id in contexts,
        "unit": [s.normalized(measure) for measure in measures],
        "table": tables.get(id(table)), "source_url": filing_url + "#" + tag["id"],
    }


def verification(raw, cik, facts, url):
    good, rejected = app.validate_facts(raw, cik, facts, app.structured, url)
    return {"verified": [asdict(f) for f in good], "rejected": rejected}


def main():
    fingerprint = read(EX / "final-answer-step5/fingerprint.json")
    assert all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha
               for name, sha in fingerprint["runtime_sha256"].items())
    bank = read(EX.parent / "question-bank-s3-draft.json")
    mapping = next(value for value in bank.values()
                   if isinstance(value, dict) and "cash_flow_debt_deterioration" in value)
    report = {}
    with ZipFile(HOLDOUT / "holdout-source-cache.zip") as archive:
        for ticker, concepts in PLANS.items():
            current = read(HERE / f"{ticker}-offline.json")
            historical = read(HOLDOUT / "results" / f"{ticker}-offline.json")
            raw = archive.read(f"{ticker}.html")
            payload = json.loads(archive.read(f"{ticker}.json"))
            cik = int(payload["cik"])
            filing = current["filing"]
            url = filing["source_url"]
            periods = {value["period_end"]: value for value in current["fiscal_metadata"].values()}
            listings = {"0": {"ticker": ticker, "cik_str": cik, "title": payload["entityName"]}}
            client = SecCompanyFactsClient(user_agent="offline", fetch_json=lambda uri, _: listings
                                           if "company_tickers" in uri else payload)
            imported = client.annual_facts_partial(ticker, tuple(int(day[:4]) for day in sorted(periods)),
                                                   filed_on_or_before=filing["filing_date"])
            scope = [fact for fact in imported.facts if fact.name in concepts and fact.period_end in periods
                     and fact.accession == filing["accession"]]
            s = app.structured
            soup = BeautifulSoup(raw, "html.parser")
            contexts = s.read_contexts(soup, cik)
            all_tables = soup.find_all("table")
            tables = {id(table): i for i, table in enumerate(all_tables, 1)}
            found, candidates = s.find_statements(soup)
            cf = payload["facts"]["us-gaap"]
            details = {}
            for name, (alternatives, anchors) in concepts.items():
                candidates_by_concept = {}
                for concept in (CONCEPTS[name], *alternatives):
                    usd = cf.get(concept, {}).get("units", {}).get("USD", [])
                    candidates_by_concept[concept] = {
                        "usd_history_count": len(usd),
                        "matching_period_end_candidates": [f for f in usd if f.get("end") in periods],
                        "same_filing_annual_candidates": [f for f in usd if f.get("end") in periods
                            and f.get("accn") == filing["accession"] and f.get("form") == "10-K"],
                    }
                details[name] = {
                    "production_concept": CONCEPTS[name],
                    "company_facts": candidates_by_concept,
                    "imported": [asdict(f) for f in scope if f.name == name],
                    "original_rows": [source_row(soup, soup.find(id=anchor), tables, contexts, url)
                                      for anchor in anchors],
                    "baseline_diagnostics": [r for r in historical["diagnostics"] if r.get("name") == name],
                    "frozen_diagnostics": [r for r in current["diagnostics"] if r.get("name") == name],
                }
            probes = {"existing_original_validation": verification(raw, cik, scope, url)}
            alternate = {"PEP": ("accounts_receivable", "AccountsNotesAndLoansReceivableNetCurrent"),
                         "JNJ": ("interest_expense", "InterestExpenseNonoperating")}[ticker]
            name, concept = alternate
            probe_facts = [
                FinancialFact(payload["entityName"], ticker, str(cik), periods[f["end"]]["fiscal_year"],
                              f.get("start"), f["end"], name, concept, f["val"], "USD", f["accn"], f["filed"], url)
                for f in details[name]["company_facts"][concept]["same_filing_annual_candidates"]
            ]
            assert len(probe_facts) == 2
            probes["unapproved_alternative_original_row_check"] = verification(raw, cik, probe_facts, url)
            if ticker == "PEP":
                first, continuation = all_tables[30], all_tables[32]
                probes["split_cash_flow_locator"] = {
                    "first_table_heading_as_seen_by_runtime": s.preceding_table_heading(first),
                    "first_table": 31, "first_table_contexts": [row["context_id"] for row in
                        details["operating_cash_flow"]["original_rows"][:2]],
                    "continuation_table": 33,
                    "continuation_heading_as_seen_by_runtime": s.preceding_table_heading(continuation),
                    "matching_continuation_contexts": [row["context_id"] for row in
                        details["operating_cash_flow"]["original_rows"][2:]],
                }
                original_locator = s.find_statements
                def controlled_locator(tree):
                    located, matching = original_locator(tree)
                    located["flow"] = (31, tree.find_all("table")[30])
                    return located, matching
                with patch.object(s, "find_statements", controlled_locator):
                    probes["diagnostic_only_when_original_cash_flow_table_is_provided"] = verification(
                        raw, cik, [f for f in scope if f.name == "operating_cash_flow"], url)
                assert len(probes["diagnostic_only_when_original_cash_flow_table_is_provided"]["verified"]) == 2
            else:
                probes["interest_label_control"] = {
                    "filing_label": details["interest_expense"]["original_rows"][0]["label"],
                    "filing_label_accepted": standalone_interest_label(details["interest_expense"]["original_rows"][0]["label"]),
                    "same_label_without_note_reference_accepted": standalone_interest_label(
                        "Interest expense, net of portion capitalized"),
                }
                probes["income_statement_row_labels"] = [
                    s.normalized(r.find(["td", "th"])) for r in s.table_rows(found["income"][1]) if r.find(["td", "th"])
                ]
            signals = []
            for old, new in zip(historical["screening"]["signals"], current["screening"]["signals"], strict=True):
                name = new["name"]
                group = mapping[name]
                assert name == old["name"]
                signals.append({"signal": name, "historical_status": old["status"], "frozen_status": new["status"],
                                "historical_missing": old["missing"], "frozen_missing": new["missing"],
                                "direct_questions": group["direct_questions"],
                                "conditional_questions": group["conditional_questions"],
                                "selection_rules": group.get("selection_rules", [])})
            report[ticker] = {"filing": filing, "statement_candidates": candidates,
                              "metrics": details, "probes": probes, "signals": signals}
    with (HERE / "source-trace.json").open("x", encoding="utf-8") as stream:
        json.dump({"step5_runtime_sha256": fingerprint["runtime_tree_sha256"], "cases": report,
                   "new_api_calls": 0}, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
