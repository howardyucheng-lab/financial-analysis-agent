import math
from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.liquidity_screening import screen_liquidity


def make_fact(year, name, value):
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=year,
        period_start=None,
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
            (2024, "current_assets", 120),
            (2024, "current_liabilities", 100),
            (2025, "current_assets", 90),
            (2025, "current_liabilities", 100),
        ]
    ]


def test_triggers_and_exact_source_membership(facts):
    results = {r["name"]: r for r in screen_liquidity(facts, "TEST", 2024, 2025)}
    assert results["low_current_ratio"]["status"] == "triggered"
    assert results["current_ratio_deterioration"]["status"] == "triggered"
    assert {(r["fiscal_year"], r["name"]) for r in results["low_current_ratio"]["sources"]} == {
        (2025, "current_assets"),
        (2025, "current_liabilities"),
    }
    assert len(results["current_ratio_deterioration"]["sources"]) == 4


def test_missing_prior_only_affects_deterioration(facts):
    results = {r["name"]: r for r in screen_liquidity(facts[1:], "TEST", 2024, 2025)}
    assert results["low_current_ratio"]["status"] == "triggered"
    assert results["current_ratio_deterioration"]["status"] == "unavailable"
    assert results["current_ratio_deterioration"]["missing"] == ["2024:current_assets"]


@pytest.mark.parametrize("value", [0, -1, math.nan, math.inf])
def test_invalid_current_liabilities_not_misclassified(facts, value):
    results = screen_liquidity([*facts[:3], replace(facts[3], value=value)], "TEST", 2024, 2025)
    assert all(r["status"] == "unavailable" for r in results)


def test_ambiguous_or_incompatible_facts_are_rejected(facts):
    with pytest.raises(ValueError, match="Duplicate"):
        screen_liquidity(facts + [facts[0]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="USD"):
        screen_liquidity([replace(facts[0], unit="EUR"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="identifiers"):
        screen_liquidity([replace(facts[0], cik="2"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="period ends"):
        screen_liquidity(
            [replace(facts[0], period_end="2024-06-30"), *facts[1:]], "TEST", 2024, 2025
        )
    with pytest.raises(ValueError, match="point-in-time"):
        screen_liquidity(
            [replace(facts[0], period_start="2024-01-01"), *facts[1:]], "TEST", 2024, 2025
        )
