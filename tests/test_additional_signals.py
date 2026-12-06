from financial_analysis_agent.tools.signals import (
    net_margin_deterioration,
    receivables_outgrow_revenue,
    revenue_profit_divergence,
)


def test_net_margin_boundary_and_missing():
    assert net_margin_deterioration(0.10, 0.08) is True
    assert net_margin_deterioration(0.10, 0.09) is False
    assert net_margin_deterioration(None, 0.09) is None


def test_divergence_and_missing():
    assert revenue_profit_divergence(100, 110, 30, 20, 15, 16) is True
    assert revenue_profit_divergence(100, 110, 30, 31, 15, 16) is False
    assert revenue_profit_divergence(100, 110, 30, 31, None, 16) is None


def test_receivables_gap_boundary_and_missing():
    assert receivables_outgrow_revenue(100, 120, 100, 110) is True
    assert receivables_outgrow_revenue(100, 105, 100, 110) is False
    assert receivables_outgrow_revenue(0, 100, 100, 110) is None
