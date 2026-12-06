import pytest

from financial_analysis_agent.tools.metrics import calculate_net_margin, calculate_operating_margin


@pytest.mark.parametrize("function", [calculate_operating_margin, calculate_net_margin])
@pytest.mark.parametrize("profit,revenue,expected", [(20, 100, .2), (-10, 100, -.1), (0, 100, 0)])
def test_profit_margin(function, profit, revenue, expected):
    assert function(profit, revenue) == pytest.approx(expected)


@pytest.mark.parametrize("function", [calculate_operating_margin, calculate_net_margin])
def test_zero_revenue(function):
    assert function(20, 0) is None
