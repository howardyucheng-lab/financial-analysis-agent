"""BC-55: same-value whitelisted concept synonyms are adopted automatically, nothing else is."""
import copy
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from s3_concept_discovery import process  # noqa: E402
from financial_analysis_agent.ingestion import FinancialFact  # noqa: E402

EX = ROOT / "docs/S3-simplified-mvp/experiments"
HTML = EX / "three-company-golden-preflight/sources/ORCL.html"
FACTS = EX / "unp-orcl-offline-preflight/sources/ORCL/ORCL.json"
CIK = 1341439
ACCESSION = "0000950170-25-087926"
URL = "https://www.sec.gov/Archives/edgar/data/1341439/000095017025087926/orcl-20250531.htm"
PERIODS = {"2024-05-31": ("2023-06-01", 52961000000, 2024), "2025-05-31": ("2024-06-01", 57399000000, 2025)}
ADOPTED = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"


@pytest.fixture(scope="module")
def orcl():
    if not HTML.exists() or not FACTS.exists():
        pytest.skip("Saved ORCL sources unavailable")
    spec = importlib.util.spec_from_file_location(
        "bc55_structured", EX / "stage7-costco-holdout/prototype.py")
    structured = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(structured)
    return HTML.read_bytes().decode("utf-8-sig"), json.loads(FACTS.read_bytes()), structured


def revenue_facts(concept="Revenues"):
    return [FinancialFact(company="Oracle", ticker="ORCL", cik=str(CIK), fiscal_year=fy, period_start=start,
                          period_end=end, name="revenue", concept=concept, value=value, unit="USD",
                          accession=ACCESSION, filed="2025-06-18", source_url=URL)
            for end, (start, value, fy) in PERIODS.items()]


def run(orcl, facts=None, company_facts=None, existing=None):
    html, saved, structured = orcl
    return process(html, CIK, facts or revenue_facts(), structured, URL,
                   saved if company_facts is None else company_facts, existing or [])


def test_orcl_revenue_synonym_is_adopted_with_anchor(orcl):
    verified, diagnostics, pending = run(orcl)
    assert {(f.period_end, f.value, f.concept) for f in verified} == {
        (end, value, ADOPTED) for end, (_, value, _) in PERIODS.items()}
    assert all(f.source_url.startswith(URL + "#") for f in verified)
    assert not pending
    adopted = [d for d in diagnostics if d["category"] == "equivalent_concept_substitution"]
    assert len(adopted) == 2 and all(d["original_concept"] == "us-gaap:Revenues" for d in adopted)


def test_company_facts_value_mismatch_stays_pending(orcl):
    changed = copy.deepcopy(orcl[1])
    for row in changed["facts"]["us-gaap"]["Revenues"]["units"]["USD"]:
        if row.get("accn") == ACCESSION and row.get("end") == "2025-05-31":
            row["val"] += 1_000_000
    verified, _, pending = run(orcl, company_facts=changed)
    assert "2025-05-31" not in {f.period_end for f in verified}
    assert any(r["period_end"] == "2025-05-31" and r["status"] == "pending_approval" for r in pending)


def test_candidate_missing_from_company_facts_stays_pending(orcl):
    changed = copy.deepcopy(orcl[1])
    del changed["facts"]["us-gaap"]["RevenueFromContractWithCustomerExcludingAssessedTax"]
    verified, _, pending = run(orcl, company_facts=changed)
    assert not verified and len(pending) == 2


def test_metric_without_whitelist_is_not_adopted(orcl):
    facts = [FinancialFact(**{**f.__dict__, "name": "operating_income"}) for f in revenue_facts()]
    verified, diagnostics, _ = run(orcl, facts=facts)
    assert not verified
    assert not [d for d in diagnostics if d["category"] == "equivalent_concept_substitution"]


def test_recorded_rejection_is_never_overridden(orcl):
    _, _, pending = run(orcl)
    assert not pending  # Baseline adoption creates no records, so build them from a no-whitelist run.
    changed = copy.deepcopy(orcl[1])
    del changed["facts"]["us-gaap"]["RevenueFromContractWithCustomerExcludingAssessedTax"]
    _, _, records = run(orcl, company_facts=changed)
    rejected = [dict(r, status="rejected", reviewer="reviewer", review_reason="not accepted",
                     reviewed_at="2026-12-09T00:00:00+00:00") for r in records]
    verified, diagnostics, _ = run(orcl, existing=rejected)
    assert not verified
    assert not [d for d in diagnostics if d["category"] == "equivalent_concept_substitution"]
