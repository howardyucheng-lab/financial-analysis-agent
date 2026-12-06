"""Add calculation context to the three cash-flow screening results."""

import math
from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.cash_flow_screening import screen_cash_flow
from financial_analysis_agent.tools.metrics import calculate_cash_conversion


def cash_flow_signal_details(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Return the existing signals with their inputs, intermediate ratios and rules.

    Relies on screen_cash_flow to validate and select input facts. Missing or
    non-finite numbers yield None in derived values, never an invented zero.
    """
    signals = screen_cash_flow(facts, ticker, previous_year, current_year)
    by_name = {signal["name"]: signal for signal in signals}

    def value(signal, year, name):
        for record in signal["sources"]:
            if record["fiscal_year"] == year and record["name"] == name:
                amount = record["value"]
                return amount if amount is not None and math.isfinite(amount) else None
        return None

    def ratio(cash, income):
        if cash is None or income is None:
            return None
        return calculate_cash_conversion(cash, income)

    weak = by_name["weak_cash_conversion"]
    current_ratio = ratio(
        value(weak, current_year, "operating_cash_flow"), value(weak, current_year, "net_income")
    )
    weak["rule"] = {"operator": "lt", "threshold": 0.8, "unit": "ratio"}
    weak["values"] = {"current_ratio": current_ratio}

    deterioration = by_name["cash_conversion_deterioration"]
    previous_ratio = ratio(
        value(deterioration, previous_year, "operating_cash_flow"),
        value(deterioration, previous_year, "net_income"),
    )
    current_ratio = ratio(
        value(deterioration, current_year, "operating_cash_flow"),
        value(deterioration, current_year, "net_income"),
    )
    change = (
        None if previous_ratio is None or current_ratio is None else current_ratio - previous_ratio
    )
    deterioration["rule"] = {"operator": "lte", "threshold": -0.25, "unit": "ratio_change"}
    deterioration["values"] = {
        "previous_ratio": previous_ratio,
        "current_ratio": current_ratio,
        "ratio_change": change,
    }

    divergence = by_name["income_cash_flow_divergence"]
    divergence["rule"] = {
        "operator": "directional",
        "description": "net income rises and operating cash flow falls",
    }
    divergence["values"] = {
        "previous_income": value(divergence, previous_year, "net_income"),
        "current_income": value(divergence, current_year, "net_income"),
        "previous_cash": value(divergence, previous_year, "operating_cash_flow"),
        "current_cash": value(divergence, current_year, "operating_cash_flow"),
    }
    return signals
