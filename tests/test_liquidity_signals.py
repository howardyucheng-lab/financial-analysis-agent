import math

from financial_analysis_agent.tools.signals import current_ratio_deterioration, low_current_ratio


def test_low_current_ratio():
    assert low_current_ratio(90, 100) is True
    assert low_current_ratio(100, 100) is False
    assert low_current_ratio(90, -100) is None
    assert low_current_ratio(None, 100) is None
    assert low_current_ratio(math.nan, 100) is None


def test_current_ratio_deterioration():
    assert current_ratio_deterioration(0.35, 0.20) is True
    assert current_ratio_deterioration(1.0, 0.90) is False
    assert current_ratio_deterioration(None, 0.85) is None
    assert current_ratio_deterioration(math.inf, 0.85) is None


def test_starbucks_signals():
    assert low_current_ratio(7_382_300_000, 10_210_400_000) is True
    assert current_ratio_deterioration(6_847_400_000 / 9_070_000_000,
                                       7_382_300_000 / 10_210_400_000) is False
