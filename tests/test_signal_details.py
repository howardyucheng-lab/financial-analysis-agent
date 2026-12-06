import pytest

from financial_analysis_agent.tools.signal_details import screen_with_details
from test_screening import fact


@pytest.fixture
def facts():
    old = dict(
        revenue=100,
        operating_income=20,
        net_income=10,
        operating_cash_flow=15,
        accounts_receivable=10,
        inventory=20,
        current_assets=100,
        current_liabilities=100,
        current_long_term_debt=10,
        noncurrent_long_term_debt=20,
        interest_expense=2,
    )
    new = dict(
        revenue=110,
        operating_income=10,
        net_income=8,
        operating_cash_flow=10,
        accounts_receivable=11,
        inventory=30,
        current_assets=90,
        current_liabilities=100,
        current_long_term_debt=10,
        noncurrent_long_term_debt=20,
        interest_expense=2,
    )
    return [
        fact(year, name, value)
        for year, data in ((2024, old), (2025, new))
        for name, value in data.items()
    ]


def test_all_signals_include_correct_details(facts):
    report = screen_with_details(facts, "TEST", 2024, 2025)
    s = {x["name"]: x for x in report["signals"]}
    assert len(s) == 13
    assert all("rule" in x and "values" in x for x in s.values())
    assert s["operating_margin_deterioration"]["values"][
        "margin_change"
    ] == pytest.approx(10 / 110 - 0.2)
    assert s["net_margin_deterioration"]["rule"]["threshold"] == -0.02
    assert s["revenue_profit_divergence"]["values"]["current_revenue"] == 110
    assert s["inventory_outgrows_revenue"]["values"]["growth_gap"] == pytest.approx(0.4)
    assert s["receivables_outgrow_revenue"]["values"]["growth_gap"] == pytest.approx(0)
    assert s["low_current_ratio"]["values"]["current_ratio"] == pytest.approx(0.9)
    assert s["current_ratio_deterioration"]["values"]["ratio_change"] == pytest.approx(
        -0.1
    )
    assert s["low_interest_coverage"]["values"]["current_ratio"] == 5
    assert s["interest_coverage_deterioration"]["values"]["relative_change"] == -0.5
    assert s["cash_flow_debt_deterioration"]["values"][
        "relative_change"
    ] == pytest.approx(-1 / 3)


def test_missing_facts_remain_unavailable_with_partial_values(facts):
    facts = [
        f
        for f in facts
        if not (f.fiscal_year == 2024 and f.name == "operating_cash_flow")
    ]
    report = screen_with_details(facts, "TEST", 2024, 2025)
    s = {x["name"]: x for x in report["signals"]}
    assert report["counts"]["unavailable"] == 3
    debt = s["cash_flow_debt_deterioration"]
    assert debt["status"] == "unavailable"
    assert debt["values"]["previous_ratio"] is None
    assert debt["values"]["current_ratio"] == pytest.approx(1 / 3)
    assert "2024:operating_cash_flow" in debt["missing"]


def test_empty_facts_keep_all_signals_unavailable():
    report = screen_with_details([], "TEST", 2024, 2025)
    assert report["counts"]["unavailable"] == 13
    assert all("rule" in s and "values" in s for s in report["signals"])
