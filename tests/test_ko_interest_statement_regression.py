"""Offline Coca-Cola interest-coverage regression using the archived 2025 10-K."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path.home() / "Desktop/financial-analysis-agent"
EXPERIMENTS = ROOT / "docs/S3-simplified-mvp/experiments"
FIXTURE = EXPERIMENTS / "s3-question-coverage-integration/live"
sys.path.insert(0, str(ROOT / "scripts"))
from s3_reconciliation import validate_facts
from s3_concept_discovery import approved_missing_facts, process as discover
from s3_r1_mapping import build
from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.signal_details import screen_with_details

def load_prototype():
    path = EXPERIMENTS / "stage7-costco-holdout/prototype.py"
    spec = importlib.util.spec_from_file_location("ko_original_prototype", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

@pytest.fixture(scope="module")
def data():
    if not (FIXTURE / "KO.html").exists():
        pytest.skip("Archived KO filing is not available")
    screening = json.loads((FIXTURE / "screening.json").read_text(encoding="utf8"))
    company = json.loads((FIXTURE / "structured.json").read_text(encoding="utf8"))
    payload = json.loads((FIXTURE / "KO.json").read_text(encoding="utf8"))
    filing = company["filing"]
    facts = [FinancialFact(**x) for x in screening["selected_facts"]]
    gaap = payload["facts"]["us-gaap"]
    for year, end in ((2024,"2024-12-31"),(2025,"2025-12-31")):
        entries = [x for x in gaap["InterestExpense"]["units"]["USD"]
                   if x.get("accn")==filing["accession"] and x.get("end")==end
                   and x.get("start")==f"{year}-01-01"]
        assert len(entries)==1
        x=entries[0]
        facts.append(FinancialFact(company="The Coca-Cola Company",ticker="KO",cik="0000021344",
            fiscal_year=year,period_start=x["start"],period_end=x["end"],name="interest_expense",
            concept="InterestExpense",value=x["val"],unit="USD",accession=x["accn"],
            filed=x["filed"],source_url=filing["source_url"]))
    return facts,(FIXTURE/"KO.html").read_bytes(),filing,gaap

def test_company_facts_and_original_statement_use_different_interest_concepts(data):
    facts,html,filing,gaap=data
    from bs4 import BeautifulSoup
    soup=BeautifulSoup(html,"html.parser")
    tags=soup.find_all("ix:nonfraction",attrs={"name":"us-gaap:InterestExpenseNonoperating"})
    by_id={x.get("id"):x for x in tags}
    assert by_id["f-143"].get_text(strip=True)=="1,654"
    assert by_id["f-144"].get_text(strip=True)=="1,656"
    values={x.period_end:x.value for x in facts if x.name=="interest_expense"}
    assert values=={"2024-12-31":1656000000,"2025-12-31":1654000000}
    assert all(x.concept=="InterestExpense" for x in facts if x.name=="interest_expense")

def test_approved_interest_concepts_verify_r1_and_screen_not_triggered(data):
    facts,html,filing,gaap=data
    mapping_file=EXPERIMENTS/"s3-concept-discovery/pending_concept_mappings.json"
    mappings=json.loads(mapping_file.read_text(encoding="utf8"))
    interest=[f for f in facts if f.name=="interest_expense"]
    candidates,issues=approved_missing_facts(mappings,[],{"facts":{"us-gaap":gaap}}, "KO",21344,
        filing["accession"],"2026-02-20",
        {"2024-12-31":{"fiscal_year":2024},"2025-12-31":{"fiscal_year":2025}},filing["source_url"])
    assert len(candidates)==2 and not issues
    company_facts={"facts":{"us-gaap":gaap}}
    verified,diagnostics,pending=discover(html,21344,candidates,load_prototype(),filing["source_url"],
                                         company_facts,mappings)
    assert len(verified)==2 and not diagnostics
    assert all(x["status"]=="approved" for x in mappings)
    r1=build("Q_INT_001",[f.__dict__ for f in verified],["2024-12-31","2025-12-31"])
    assert r1["status"]=="verified"
    values={m["label"]:m["value"] for m in r1["metrics"]}
    assert values["Interest expense change"]=="-2000000"
    assert abs(float(values["Interest expense change rate"])-(-0.12077294685990338))<1e-12
    screening_facts=[f for f in facts if f.name!="interest_expense"]
    verified,_=validate_facts(html,21344,screening_facts,load_prototype(),filing["source_url"])
    verified += [x for x in facts if x.name=="interest_expense"]
    report=screen_with_details(verified,"KO",2024,2025)
    signals={x["name"]:x for x in report["signals"]}
    assert signals["low_interest_coverage"]["status"]=="not_triggered"
    assert signals["interest_coverage_deterioration"]["status"]=="not_triggered"
