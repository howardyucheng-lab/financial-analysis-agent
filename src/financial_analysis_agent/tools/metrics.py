"""Deterministic financial metric calculations."""


def calculate_revenue_growth(previous: float, current: float) -> float | None:
    """Return revenue growth as a decimal, or None when the base is zero."""
    if previous == 0:
        return None
    return (current - previous) / previous


def calculate_operating_margin(operating_income: float, revenue: float) -> float | None:
    """Return operating margin as a decimal, or None for zero revenue."""
    if revenue == 0:
        return None
    return operating_income / revenue


def calculate_net_margin(net_income: float, revenue: float) -> float | None:
    """Return net margin as a decimal, or None for zero revenue."""
    if revenue == 0:
        return None
    return net_income / revenue


def calculate_cash_conversion(operating_cash_flow: float, net_income: float) -> float | None:
    """Return operating cash flow / net income when net income is positive."""
    if net_income <= 0:
        return None
    return operating_cash_flow / net_income


def calculate_earnings_cash_gap(net_income: float, operating_cash_flow: float) -> float:
    """Return net income minus operating cash flow, in the input currency units."""
    return net_income - operating_cash_flow


def calculate_receivables_to_revenue(accounts_receivable: float, revenue: float) -> float | None:
    """Return year-end receivables divided by annual revenue, or None for zero revenue."""
    if revenue == 0:
        return None
    return accounts_receivable / revenue


def calculate_inventory_to_revenue(inventory: float, revenue: float) -> float | None:
    """Return year-end inventory divided by annual revenue, or None for zero revenue."""
    if revenue == 0:
        return None
    return inventory / revenue


def calculate_current_ratio(current_assets: float, current_liabilities: float) -> float | None:
    """Return current assets divided by positive current liabilities."""
    if current_liabilities <= 0:
        return None
    return current_assets / current_liabilities


def calculate_interest_coverage(operating_income: float, interest_expense: float) -> float | None:
    """Return operating income divided by positive interest expense."""
    if interest_expense <= 0:
        return None
    return operating_income / interest_expense


def calculate_cash_flow_to_debt(
    operating_cash_flow: float, current_debt: float, noncurrent_debt: float
) -> float | None:
    """Compare cash flow with selected current and noncurrent long-term debt."""
    total_debt = current_debt + noncurrent_debt
    if total_debt <= 0:
        return None
    return operating_cash_flow / total_debt
