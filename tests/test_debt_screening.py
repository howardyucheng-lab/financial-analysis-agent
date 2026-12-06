import math
from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.debt_screening import screen_debt_coverage


def make_fact(year, name, value):
    is_flow = name in ("operating_income", "interest_expense", "operating_cash_flow")
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=year,
        period_start=f"{year}-01-01" if is_flow else None,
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
            (2024, "operating_income", 500),
            (2024, "interest_expense", 100),
            (2024, "operating_cash_flow", 500),
            (2024, "current_long_term_debt", 200),
            (2024, "noncurrent_long_term_debt", 800),
            (2025, "operating_income", 200),
            (2025, "interest_expense", 100),
            (2025, "operating_cash_flow", 200),
            (2025, "current_long_term_debt", 200),
            (2025, "noncurrent_long_term_debt", 800),
        ]
    ]


def test_three_signals_and_provenance(facts):
    results = {r["name"]: r for r in screen_debt_coverage(facts, "TEST", 2024, 2025)}
    assert all(r["status"] == "triggered" for r in results.values())
    assert len(results["low_interest_coverage"]["sources"]) == 2
    assert len(results["interest_coverage_deterioration"]["sources"]) == 4
    assert {
        (r["fiscal_year"], r["name"]) for r in results["cash_flow_debt_deterioration"]["sources"]
    } == {
        (y, n)
        for y in (2024, 2025)
        for n in ("operating_cash_flow", "current_long_term_debt", "noncurrent_long_term_debt")
    }


def test_missing_prior_data_only_affects_related_rules(facts):
    results = {r["name"]: r for r in screen_debt_coverage(facts[1:], "TEST", 2024, 2025)}
    assert results["low_interest_coverage"]["status"] == "triggered"
    assert results["interest_coverage_deterioration"]["status"] == "unavailable"
    assert results["interest_coverage_deterioration"]["missing"] == ["2024:operating_income"]
    assert results["cash_flow_debt_deterioration"]["status"] == "triggered"


@pytest.mark.parametrize("value", [0, -1, math.nan, math.inf])
def test_invalid_current_interest_is_unavailable(facts, value):
    changed = [*facts[:6], replace(facts[6], value=value), *facts[7:]]
    results = screen_debt_coverage(changed, "TEST", 2024, 2025)
    assert results[0]["status"] == results[1]["status"] == "unavailable"
    assert results[2]["status"] == "triggered"


def test_incompatible_facts_are_rejected(facts):
    with pytest.raises(ValueError, match="Duplicate"):
        screen_debt_coverage(facts + [facts[0]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="USD"):
        screen_debt_coverage([replace(facts[0], unit="EUR"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="identifiers"):
        screen_debt_coverage([replace(facts[0], cik="2"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="period ends"):
        screen_debt_coverage(
            [replace(facts[0], period_end="2024-06-30"), *facts[1:]], "TEST", 2024, 2025
        )
    with pytest.raises(ValueError, match="point-in-time"):
        screen_debt_coverage(
            [*facts[:3], replace(facts[3], period_start="2024-01-01"), *facts[4:]],
            "TEST",
            2024,
            2025,
        )
