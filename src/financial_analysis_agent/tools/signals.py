"""Initial screening signals; thresholds are project assumptions, not credit ratings."""

import math

from financial_analysis_agent.tools.metrics import (
    calculate_cash_conversion,
    calculate_current_ratio,
    calculate_interest_coverage,
)


def operating_margin_deterioration(previous_margin, current_margin, threshold=0.02):
    """Return True when margin falls by at least the threshold; None if unavailable."""
    if previous_margin is None or current_margin is None:
        return None
    if not math.isfinite(previous_margin) or not math.isfinite(current_margin):
        return None
    change = current_margin - previous_margin
    return change <= -threshold or math.isclose(change, -threshold, rel_tol=0, abs_tol=1e-12)


def inventory_outgrows_revenue(
    previous_inventory, current_inventory, previous_revenue, current_revenue, threshold=0.10
):
    """Compare growth rates only when both prior-period bases are positive."""
    values = (previous_inventory, current_inventory, previous_revenue, current_revenue)
    if any(value is None for value in values) or previous_inventory <= 0 or previous_revenue <= 0:
        return None
    if not all(math.isfinite(value) for value in values):
        return None
    inventory_growth = (current_inventory - previous_inventory) / previous_inventory
    revenue_growth = (current_revenue - previous_revenue) / previous_revenue
    gap = inventory_growth - revenue_growth
    return gap >= threshold or math.isclose(gap, threshold, rel_tol=0, abs_tol=1e-12)


def net_margin_deterioration(previous_margin, current_margin, threshold=0.02):
    """Flag net margin deterioration using the same percentage-point rule."""
    return operating_margin_deterioration(previous_margin, current_margin, threshold)


def revenue_profit_divergence(
    previous_revenue, current_revenue, previous_operating, current_operating,
    previous_net, current_net,
):
    """Flag higher revenue with lower operating income or net income."""
    values = (previous_revenue, current_revenue, previous_operating, current_operating,
              previous_net, current_net)
    if any(value is None for value in values):
        return None
    if not all(math.isfinite(value) for value in values):
        return None
    return current_revenue > previous_revenue and (
        current_operating < previous_operating or current_net < previous_net
    )


def receivables_outgrow_revenue(
    previous_receivables, current_receivables, previous_revenue, current_revenue, threshold=0.10
):
    """Compare receivables and revenue growth when prior-period bases are positive."""
    return inventory_outgrows_revenue(
        previous_receivables, current_receivables, previous_revenue, current_revenue, threshold
    )


def weak_cash_conversion(cash_flow, net_income):
    """Flag cash conversion below 0.8 when net income is positive."""
    if cash_flow is None or net_income is None:
        return None
    if not math.isfinite(cash_flow) or not math.isfinite(net_income):
        return None
    ratio = calculate_cash_conversion(cash_flow, net_income)
    if ratio is None:
        return None
    return bool(ratio < 0.8)


def cash_conversion_deterioration(previous_ratio, current_ratio):
    """Flag a decline of at least 0.25 in valid cash conversion ratios."""
    if previous_ratio is None or current_ratio is None:
        return None
    if not math.isfinite(previous_ratio) or not math.isfinite(current_ratio):
        return None
    change = current_ratio - previous_ratio
    return bool(change <= -0.25 or math.isclose(change, -0.25, rel_tol=0, abs_tol=1e-12))


def income_cash_flow_divergence(previous_income, current_income, previous_cash, current_cash):
    """Flag rising net income alongside declining operating cash flow."""
    values = (previous_income, current_income, previous_cash, current_cash)
    if any(value is None for value in values):
        return None
    if not all(math.isfinite(value) for value in values):
        return None
    return bool(current_income > previous_income and current_cash < previous_cash)


def low_current_ratio(current_assets, current_liabilities):
    """Flag a current ratio below 1, or return None for unavailable inputs."""
    if current_assets is None or current_liabilities is None:
        return None
    if not math.isfinite(current_assets) or not math.isfinite(current_liabilities):
        return None
    ratio = calculate_current_ratio(current_assets, current_liabilities)
    return None if ratio is None else bool(ratio < 1.0)


def current_ratio_deterioration(previous_ratio, current_ratio):
    """Flag a decline of at least 0.15 in the current ratio."""
    if previous_ratio is None or current_ratio is None:
        return None
    if not math.isfinite(previous_ratio) or not math.isfinite(current_ratio):
        return None
    change = current_ratio - previous_ratio
    return bool(change <= -0.15 or math.isclose(change, -0.15, rel_tol=0, abs_tol=1e-12))


def low_interest_coverage(operating_income, interest_expense):
    """Flag interest coverage below 3.0 when the inputs are usable."""
    if operating_income is None or interest_expense is None:
        return None
    if not math.isfinite(operating_income) or not math.isfinite(interest_expense):
        return None
    ratio = calculate_interest_coverage(operating_income, interest_expense)
    return None if ratio is None else bool(ratio < 3.0)


def _relative_deterioration(previous, current, threshold):
    """Flag a relative decline at the threshold; require a positive prior ratio."""
    if previous is None or current is None:
        return None
    if not math.isfinite(previous) or not math.isfinite(current) or previous <= 0:
        return None
    change = (current - previous) / previous
    if not math.isfinite(change):
        return None
    return bool(change <= -threshold or math.isclose(change, -threshold, rel_tol=0, abs_tol=1e-12))


def interest_coverage_deterioration(previous, current):
    """Flag interest coverage declining by at least 25% relative to the prior period."""
    return _relative_deterioration(previous, current, 0.25)


def cash_flow_debt_deterioration(previous, current):
    """Flag cash-flow-to-selected-debt declining by at least 20% relative to prior period."""
    return _relative_deterioration(previous, current, 0.20)
