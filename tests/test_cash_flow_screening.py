from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.cash_flow_screening import screen_cash_flow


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
        make_fact(y, n, v)
        for y, n, v in [
            (2024, "net_income", 100),
            (2024, "operating_cash_flow", 150),
            (2025, "net_income", 120),
            (2025, "operating_cash_flow", 60),
        ]
    ]


def test_triggers_and_preserves_exact_sources(facts):
    result = {r["name"]: r for r in screen_cash_flow(facts, "TEST", 2024, 2025)}
    assert all(r["status"] == "triggered" for r in result.values())
    assert {(r["fiscal_year"], r["name"]) for r in result["weak_cash_conversion"]["sources"]} == {
        (2025, "net_income"),
        (2025, "operating_cash_flow"),
    }
    assert len(result["cash_conversion_deterioration"]["sources"]) == 4


def test_missing_prior_fact_does_not_disable_current_rule(facts):
    result = {r["name"]: r for r in screen_cash_flow(facts[1:], "TEST", 2024, 2025)}
    assert result["weak_cash_conversion"]["status"] == "triggered"
    assert result["cash_conversion_deterioration"]["status"] == "unavailable"
    assert result["cash_conversion_deterioration"]["missing"] == ["2024:net_income"]
    assert result["income_cash_flow_divergence"]["status"] == "unavailable"


def test_zero_income_is_not_treated_as_not_triggered(facts):
    changed = [*facts[:2], replace(facts[2], value=0), facts[3]]
    result = {r["name"]: r for r in screen_cash_flow(changed, "TEST", 2024, 2025)}
    assert result["weak_cash_conversion"]["status"] == "unavailable"
    assert result["cash_conversion_deterioration"]["status"] == "unavailable"


def test_incompatible_inputs_are_rejected(facts):
    with pytest.raises(ValueError, match="Duplicate fact"):
        screen_cash_flow(facts + [facts[0]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="USD"):
        screen_cash_flow([replace(facts[0], unit="EUR"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="periods"):
        screen_cash_flow(
            [replace(facts[0], period_start="2024-04-01"), *facts[1:]], "TEST", 2024, 2025
        )
    with pytest.raises(ValueError, match="identifiers"):
        screen_cash_flow([replace(facts[0], cik="2"), *facts[1:]], "TEST", 2024, 2025)
