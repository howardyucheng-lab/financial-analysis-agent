import pytest

from financial_analysis_agent.tools.metrics import (
    calculate_inventory_to_revenue,
    calculate_receivables_to_revenue,
)


@pytest.mark.parametrize(
    "function", [calculate_receivables_to_revenue, calculate_inventory_to_revenue]
)
def test_ratio_and_zero_cases(function):
    assert function(20, 100) == pytest.approx(0.2)
    assert function(0, 100) == 0
    assert function(20, 0) is None


def test_starbucks_2025_ratios():
    assert calculate_receivables_to_revenue(1_277_500_000, 37_184_400_000) == pytest.approx(
        0.0343558, abs=1e-7
    )
    assert calculate_inventory_to_revenue(2_185_600_000, 37_184_400_000) == pytest.approx(
        0.0587773, abs=1e-7
    )
