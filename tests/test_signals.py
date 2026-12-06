from financial_analysis_agent.tools.signals import (
    inventory_outgrows_revenue,
    operating_margin_deterioration,
)


def test_margin_signal_and_missing_values():
    assert operating_margin_deterioration(0.10, 0.07) is True
    assert operating_margin_deterioration(0.10, 0.09) is False
    assert operating_margin_deterioration(0.10, 0.08) is True
    assert operating_margin_deterioration(None, 0.09) is None


def test_inventory_signal_and_invalid_base():
    assert inventory_outgrows_revenue(100, 130, 100, 110) is True
    assert inventory_outgrows_revenue(100, 105, 100, 110) is False
    assert inventory_outgrows_revenue(100, 120, 100, 110) is True
    assert inventory_outgrows_revenue(0, 100, 100, 110) is None
    assert inventory_outgrows_revenue(100, None, 100, 110) is None
