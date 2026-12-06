from financial_analysis_agent.tools.metrics import calculate_revenue_growth


def test_revenue_growth() -> None:
    assert calculate_revenue_growth(100, 120) == 0.20


def test_revenue_decline() -> None:
    assert calculate_revenue_growth(100, 80) == -0.20


def test_no_revenue_change() -> None:
    assert calculate_revenue_growth(100, 100) == 0


def test_zero_base_has_no_growth_rate() -> None:
    assert calculate_revenue_growth(0, 120) is None
