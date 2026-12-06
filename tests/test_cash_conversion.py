import pytest

from financial_analysis_agent.tools.metrics import (
    calculate_cash_conversion,
    calculate_earnings_cash_gap,
)


@pytest.mark.parametrize("cash,income,expected", [(120, 100, 1.2), (-20, 100, -0.2)])
def test_cash_conversion(cash, income, expected):
    assert calculate_cash_conversion(cash, income) == pytest.approx(expected)


@pytest.mark.parametrize("income", [0, -100])
def test_nonpositive_income_has_no_conversion_ratio(income):
    assert calculate_cash_conversion(120, income) is None


@pytest.mark.parametrize("income,cash,expected", [(100, 120, -20), (100, 80, 20), (-10, -20, 10)])
def test_earnings_cash_gap(income, cash, expected):
    assert calculate_earnings_cash_gap(income, cash) == expected
