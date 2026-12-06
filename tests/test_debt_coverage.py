import pytest

from financial_analysis_agent.tools.metrics import (
    calculate_cash_flow_to_debt,
    calculate_current_ratio,
    calculate_interest_coverage,
)


@pytest.mark.parametrize("liabilities", [0, -1])
def test_current_ratio_nonpositive_liabilities(liabilities):
    assert calculate_current_ratio(150, liabilities) is None


def test_current_ratio():
    assert calculate_current_ratio(150, 100) == 1.5


@pytest.mark.parametrize("expense", [0, -1])
def test_interest_coverage_nonpositive_expense(expense):
    assert calculate_interest_coverage(500, expense) is None


def test_interest_coverage_preserves_loss():
    assert calculate_interest_coverage(-100, 100) == -1


def test_cash_flow_to_debt():
    assert calculate_cash_flow_to_debt(300, 200, 800) == pytest.approx(0.3)
    assert calculate_cash_flow_to_debt(-100, 200, 800) == pytest.approx(-0.1)
    assert calculate_cash_flow_to_debt(300, 0, 0) is None
    assert calculate_cash_flow_to_debt(300, -10, 0) is None
