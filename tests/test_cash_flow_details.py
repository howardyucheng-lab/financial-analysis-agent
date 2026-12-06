from dataclasses import replace

import pytest

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.cash_flow_details import cash_flow_signal_details


def fact(year, name, value):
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
        fact(y, n, v)
        for y, n, v in [
            (2024, "net_income", 100),
            (2024, "operating_cash_flow", 150),
            (2025, "net_income", 120),
            (2025, "operating_cash_flow", 60),
        ]
    ]


def test_values_rules_and_exact_sources(facts):
    result = {s["name"]: s for s in cash_flow_signal_details(facts, "TEST", 2024, 2025)}
    weak = result["weak_cash_conversion"]
    assert weak["status"] == "triggered"
    assert weak["values"]["current_ratio"] == pytest.approx(0.5)
    assert weak["rule"] == {"operator": "lt", "threshold": 0.8, "unit": "ratio"}
    deterioration = result["cash_conversion_deterioration"]
    assert deterioration["values"] == {
        "previous_ratio": 1.5,
        "current_ratio": 0.5,
        "ratio_change": -1.0,
    }
    assert len(deterioration["sources"]) == 4
    divergence = result["income_cash_flow_divergence"]
    assert divergence["values"] == {
        "previous_income": 100,
        "current_income": 120,
        "previous_cash": 150,
        "current_cash": 60,
    }
    assert divergence["rule"]["operator"] == "directional"
    assert {(r["fiscal_year"], r["name"]) for r in weak["sources"]} == {
        (2025, "net_income"),
        (2025, "operating_cash_flow"),
    }


def test_missing_prior_flow_is_not_a_zero(facts):
    result = {
        s["name"]: s for s in cash_flow_signal_details(facts[0:1] + facts[2:], "TEST", 2024, 2025)
    }
    assert result["weak_cash_conversion"]["status"] == "triggered"
    assert result["cash_conversion_deterioration"]["status"] == "unavailable"
    assert result["cash_conversion_deterioration"]["values"]["previous_ratio"] is None
    assert result["income_cash_flow_divergence"]["values"]["previous_cash"] is None


def test_nonpositive_income_is_unavailable(facts):
    changed = [*facts[:2], replace(facts[2], value=0), facts[3]]
    result = {s["name"]: s for s in cash_flow_signal_details(changed, "TEST", 2024, 2025)}
    assert result["weak_cash_conversion"]["status"] == "unavailable"
    assert result["weak_cash_conversion"]["values"]["current_ratio"] is None
    assert result["cash_conversion_deterioration"]["values"]["ratio_change"] is None
