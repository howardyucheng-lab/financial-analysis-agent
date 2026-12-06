from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.working_capital_screening import screen_working_capital


def make_fact(year, name, value):
    return FinancialFact(
        company="Example",
        ticker="TEST",
        cik="0000000001",
        fiscal_year=year,
        period_start=f"{year}-01-01" if name == "revenue" else None,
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
            (2024, "revenue", 100),
            (2025, "revenue", 110),
            (2024, "accounts_receivable", 100),
            (2025, "accounts_receivable", 105),
            (2024, "inventory", 100),
            (2025, "inventory", 130),
        ]
    ]


def test_both_signals_and_sources(facts):
    result = {r["name"]: r for r in screen_working_capital(facts, "TEST", 2024, 2025)}
    assert result["receivables_outgrow_revenue"]["status"] == "not_triggered"
    assert result["inventory_outgrows_revenue"]["status"] == "triggered"
    assert {
        (r["fiscal_year"], r["name"]) for r in result["inventory_outgrows_revenue"]["sources"]
    } == {(2024, "revenue"), (2025, "revenue"), (2024, "inventory"), (2025, "inventory")}


def test_missing_fact_only_affects_related_signal(facts):
    result = {r["name"]: r for r in screen_working_capital(facts[:-1], "TEST", 2024, 2025)}
    assert result["inventory_outgrows_revenue"]["status"] == "unavailable"
    assert result["inventory_outgrows_revenue"]["missing"] == ["2025:inventory"]
    assert result["receivables_outgrow_revenue"]["status"] == "not_triggered"


def test_invalid_base_and_inputs(facts):
    changed = [*facts[:4], replace(facts[4], value=0), facts[5]]
    assert screen_working_capital(changed, "TEST", 2024, 2025)[1]["status"] == "unavailable"
    with pytest.raises(ValueError, match="Duplicate"):
        screen_working_capital(facts + [facts[0]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="USD"):
        screen_working_capital([replace(facts[0], unit="EUR"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="identifiers"):
        screen_working_capital([replace(facts[0], cik="2"), *facts[1:]], "TEST", 2024, 2025)
    with pytest.raises(ValueError, match="period ends"):
        screen_working_capital(
            [replace(facts[0], period_end="2024-06-30"), *facts[1:]], "TEST", 2024, 2025
        )
    with pytest.raises(ValueError, match="point-in-time"):
        screen_working_capital(
            [*facts[:2], replace(facts[2], period_start="2024-01-01"), *facts[3:]],
            "TEST",
            2024,
            2025,
        )
    with pytest.raises(ValueError, match="not annual"):
        screen_working_capital(
            [replace(facts[0], period_start="2024-10-01"), *facts[1:]], "TEST", 2024, 2025
        )
