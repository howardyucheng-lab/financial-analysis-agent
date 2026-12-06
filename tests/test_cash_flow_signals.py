import math

from financial_analysis_agent.tools.signals import (
    cash_conversion_deterioration,
    income_cash_flow_divergence,
    weak_cash_conversion,
)


def test_weak_conversion():
    assert weak_cash_conversion(70, 100) is True
    assert weak_cash_conversion(-10, 100) is True
    assert weak_cash_conversion(80, 100) is False
    assert weak_cash_conversion(100, 0) is None
    assert weak_cash_conversion(100, -1) is None
    assert weak_cash_conversion(None, 100) is None
    assert weak_cash_conversion(math.nan, 100) is None


def test_conversion_deterioration():
    assert cash_conversion_deterioration(1.0, 0.75) is True
    assert cash_conversion_deterioration(1.0, 0.9) is False
    assert cash_conversion_deterioration(None, 0.9) is None
    assert cash_conversion_deterioration(math.inf, 0.9) is None


def test_income_cash_divergence():
    assert income_cash_flow_divergence(100, 120, 100, 80) is True
    assert income_cash_flow_divergence(100, 90, 100, 80) is False
    assert income_cash_flow_divergence(None, 120, 100, 80) is None
    assert income_cash_flow_divergence(100, 120, math.nan, 80) is None


def test_starbucks_does_not_trigger_these_three_signals():
    assert weak_cash_conversion(4_747_500_000, 1_856_400_000) is False
    assert cash_conversion_deterioration(6_095_600_000 / 3_760_900_000,
                                         4_747_500_000 / 1_856_400_000) is False
    assert income_cash_flow_divergence(3_760_900_000, 1_856_400_000,
                                      6_095_600_000, 4_747_500_000) is False
