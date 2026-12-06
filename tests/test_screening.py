from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts


def fact(year, name, value):
    flows = {"revenue", "operating_income", "net_income", "operating_cash_flow", "interest_expense"}
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=year,
        period_start=f"{year}-01-01" if name in flows else None,
        period_end=f"{year}-12-31",
        name=name,
        concept=name,
        value=value,
        unit="USD",
        accession=f"filing-{year}",
        filed=f"{year + 1}-02-01",
        source_url="https://data.sec.gov/example",
    )


@pytest.fixture
def facts():
    old = {
        "revenue": 100,
        "operating_income": 20,
        "net_income": 10,
        "operating_cash_flow": 15,
        "accounts_receivable": 10,
        "inventory": 20,
        "current_assets": 100,
        "current_liabilities": 100,
        "current_long_term_debt": 10,
        "noncurrent_long_term_debt": 20,
        "interest_expense": 2,
    }
    new = {
        "revenue": 110,
        "operating_income": 10,
        "net_income": 8,
        "operating_cash_flow": 10,
        "accounts_receivable": 11,
        "inventory": 30,
        "current_assets": 90,
        "current_liabilities": 100,
        "current_long_term_debt": 10,
        "noncurrent_long_term_debt": 20,
        "interest_expense": 2,
    }
    return [
        fact(year, name, value)
        for year, data in [(2024, old), (2025, new)]
        for name, value in data.items()
    ]


def test_combines_distinct_rules_and_preserves_sources(facts):
    result = screen_financial_facts(facts, "TEST", 2024, 2025)
    assert len(result["signals"]) == 13
    assert len({s["name"] for s in result["signals"]}) == 13
    assert sum(result["counts"].values()) == 13
    assert all(s["sources"] for s in result["signals"])
    assert all(source["accession"] for signal in result["signals"] for source in signal["sources"])


def test_missing_cash_flow_keeps_unrelated_rules_available(facts):
    incomplete = [
        x for x in facts if not (x.fiscal_year == 2024 and x.name == "operating_cash_flow")
    ]
    result = {
        s["name"]: s for s in screen_financial_facts(incomplete, "TEST", 2024, 2025)["signals"]
    }
    assert result["cash_conversion_deterioration"]["status"] == "unavailable"
    assert result["income_cash_flow_divergence"]["status"] == "unavailable"
    assert result["cash_flow_debt_deterioration"]["status"] == "unavailable"
    assert result["low_current_ratio"]["status"] == "triggered"
    assert "2024:operating_cash_flow" in result["cash_conversion_deterioration"]["missing"]


def test_inconsistent_company_or_period_is_rejected(facts):
    with pytest.raises(ValueError, match="identifiers"):
        screen_financial_facts([replace(facts[0], cik="2"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="period ends"):
        screen_financial_facts(
            [replace(facts[0], period_end="2024-06-30"), *facts[1:]], "TEST", 2024, 2025
        )


def test_empty_data_yields_unavailable_not_false():
    result = screen_financial_facts([], "TEST", 2024, 2025)
    assert result["counts"] == {"triggered": 0, "not_triggered": 0, "unavailable": 13}
