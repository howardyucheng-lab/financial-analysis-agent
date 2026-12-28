"""BC-69: verified revenue is compared with the SEC value as an amount, not as text."""
import copy
import sys
from pathlib import Path

import pytest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "scripts"), str(Path(__file__).resolve().parents[1] / "src")]
from s3_concept_discovery import verified_revenue_fallback

PERIODS = {"2024-12-31": {"fiscal_year": 2024}, "2025-12-31": {"fiscal_year": 2025}}


def company(usd, api):
    """One verified revenue row, as the engine saves it. Sherwin-Williams prints 23,574.3 (millions)."""
    values = {end: {"usd": u, "api_values": a, "concept": "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "dimensions": [],
                    "period_start": end[:4] + "-01-01"} for end, u, a in zip(PERIODS, usd, api)}
    return {"cik": 89800, "requirements": {"Q_REV_001": {"R1": {"status": "Pass", "rows": [{"statement": "income", "values": values}]}}},
            "filing": {"ticker": "SHW", "accession": "0000089800-26-000008", "filing_date": "2026-02-20", "source_url": "https://www.sec.gov/x.htm"}}


def amounts(co, existing=()):
    return [f.value for f in verified_revenue_fallback(co, list(existing), PERIODS, "THE SHERWIN-WILLIAMS COMPANY")]


def test_one_decimal_in_millions_is_the_same_amount():
    assert amounts(company(["23098500000.0", "23574300000.0"], [["23098500000"], ["23574300000"]])) == [23098500000, 23574300000]


def test_whole_millions_still_work():
    assert amounts(company(["36441000000", "38537000000"], [["36441000000"], ["38537000000"]])) == [36441000000, 38537000000]


@pytest.mark.parametrize("usd, api", [
    (["23098500000.0", "23574300000.0"], [["23098500000"], ["23574300001"]]),                 # one dollar apart
    (["23098500000.0", "23574300000.0"], [["23098500000"], ["23574300000", "23600000000"]]),  # SEC data holds two different amounts
    (["23098500000.0", "23574300000.0"], [["23098500000"], []]),                              # no SEC amount
    (["23098500000.0", "23574300000.5"], [["23098500000"], ["23574300000.5"]]),               # not a whole number of dollars
    (["23098500000.0", "-23574300000.0"], [["23098500000"], ["23574300000"]]),                # sign differs
])
def test_a_real_difference_is_still_refused(usd, api):
    assert amounts(company(usd, api)) == []


@pytest.mark.parametrize("change", [
    lambda c: c["requirements"]["Q_REV_001"]["R1"].update(status="Unresolved"),
    lambda c: c["requirements"]["Q_REV_001"]["R1"]["rows"][0].update(statement="flow"),
    lambda c: c["requirements"]["Q_REV_001"]["R1"]["rows"][0]["values"]["2025-12-31"].update(dimensions=["us-gaap:StatementBusinessSegmentsAxis"]),
    lambda c: c["requirements"]["Q_REV_001"]["R1"]["rows"][0]["values"]["2025-12-31"].update(concept="us-gaap:Revenues"),
    lambda c: c["requirements"]["Q_REV_001"]["R1"]["rows"][0]["values"]["2025-12-31"].update(period_start=None),
    lambda c: c["requirements"]["Q_REV_001"]["R1"]["rows"][0]["values"].pop("2024-12-31"),
])
def test_the_other_conditions_are_unchanged(change):
    co = copy.deepcopy(company(["23098500000.0", "23574300000.0"], [["23098500000"], ["23574300000"]]))
    change(co)
    assert amounts(co) == []
