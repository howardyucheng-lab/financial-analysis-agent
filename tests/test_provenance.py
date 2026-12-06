import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.provenance import find_fact, source_record


@pytest.fixture
def revenue_fact():
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=2025,
        period_start="2025-01-01",
        period_end="2025-12-31",
        name="revenue",
        concept="Revenues",
        value=100,
        unit="USD",
        accession="0000000001-26-000001",
        filed="2026-02-01",
        source_url="https://data.sec.gov/example",
    )


def test_unique_fact_and_provenance(revenue_fact):
    fact = find_fact([revenue_fact], "TEST", 2025, "revenue")
    record = source_record(fact)
    assert record["value"] == 100
    assert record["filed"] == "2026-02-01"
    assert record["accession"] == "0000000001-26-000001"
    assert record["source_url"] == "https://data.sec.gov/example"


@pytest.mark.parametrize("duplicate", [False, True])
def test_missing_or_duplicate_facts_are_rejected(revenue_fact, duplicate):
    facts = [revenue_fact, revenue_fact] if duplicate else []
    with pytest.raises(ValueError, match="exactly one match"):
        find_fact(facts, "TEST", 2025, "revenue")
