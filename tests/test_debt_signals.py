import math

import pytest

from financial_analysis_agent.tools.signals import (
    cash_flow_debt_deterioration,
    interest_coverage_deterioration,
    low_interest_coverage,
)


def test_low_interest_coverage():
    assert low_interest_coverage(200, 100) is True
    assert low_interest_coverage(300, 100) is False
    assert low_interest_coverage(-100, 100) is True
    assert low_interest_coverage(100, 0) is None
    assert low_interest_coverage(100, -1) is None
    assert low_interest_coverage(None, 100) is None
    assert low_interest_coverage(math.nan, 100) is None


@pytest.mark.parametrize(
    'function,previous,boundary,above',
    [(interest_coverage_deterioration, 4.0, 3.0, 3.5),
     (cash_flow_debt_deterioration, 1.0, 0.8, 0.9)],
)
def test_deterioration(function, previous, boundary, above):
    assert function(previous, boundary) is True
    assert function(previous, above) is False
    assert function(previous, -1) is True
    assert function(0, boundary) is None
    assert function(-1, boundary) is None
    assert function(None, boundary) is None
    assert function(math.inf, boundary) is None


def test_starbucks_expected_outcomes():
    assert low_interest_coverage(2_936_600_000, 542_600_000) is False
    assert interest_coverage_deterioration(
        5_408_800_000 / 562_000_000, 2_936_600_000 / 542_600_000
    ) is True
    assert cash_flow_debt_deterioration(
        6_095_600_000 / (1_248_900_000 + 14_319_500_000),
        4_747_500_000 / (1_498_900_000 + 14_575_900_000),
    ) is True
