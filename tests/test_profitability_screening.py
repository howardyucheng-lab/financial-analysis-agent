from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.profitability_screening import screen_profitability


def make_fact(year, name, value):
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=year,
        period_start=f"{year}-01-01",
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
    return [
        make_fact(year, name, value)
        for year, name, value in [
            (2024, "revenue", 100),
            (2025, "revenue", 110),
            (2024, "operating_income", 20),
            (2025, "operating_income", 10),
            (2024, "net_income", 10),
            (2025, "net_income", 8),
        ]
    ]


def test_screen_preserves_inputs_and_flags(facts):
    result = {x["name"]: x for x in screen_profitability(facts, "TEST", 2024, 2025)}
    assert result["operating_margin_deterioration"]["status"] == "triggered"
    assert result["net_margin_deterioration"]["status"] == "triggered"
    assert result["revenue_profit_divergence"]["status"] == "triggered"
    assert {
        (x["fiscal_year"], x["name"]) for x in result["net_margin_deterioration"]["sources"]
    } == {(2024, "revenue"), (2025, "revenue"), (2024, "net_income"), (2025, "net_income")}


def test_missing_input_is_unavailable_not_false(facts):
    result = {x["name"]: x for x in screen_profitability(facts[:-1], "TEST", 2024, 2025)}
    assert result["net_margin_deterioration"]["status"] == "unavailable"
    assert result["net_margin_deterioration"]["missing"] == ["2025:net_income"]
    assert result["operating_margin_deterioration"]["status"] == "triggered"


def test_rejects_ambiguous_or_incompatible_inputs(facts):
    with pytest.raises(ValueError, match="Duplicate fact"):
        screen_profitability(facts + [facts[0]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="USD"):
        screen_profitability([replace(facts[0], unit="EUR"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="period ends"):
        screen_profitability(
            [replace(facts[0], period_end="2024-06-30"), *facts[1:]], "TEST", 2024, 2025
        )


def test_zero_revenue_makes_margin_unavailable(facts):
    result = screen_profitability([replace(facts[0], value=0), *facts[1:]], "TEST", 2024, 2025)
    assert result[0]["status"] == "unavailable"
    assert result[1]["status"] == "unavailable"
