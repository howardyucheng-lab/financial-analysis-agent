"""Describe the ten non-cash screening signals using their selected sources.

Rules describe existing project assumptions; they are not credit assessments.
"""

import math
from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.attach_details import attach_details
from financial_analysis_agent.tools.cash_flow_details import cash_flow_signal_details
from financial_analysis_agent.tools.metrics import (
    calculate_cash_flow_to_debt,
    calculate_current_ratio,
    calculate_interest_coverage,
)
from financial_analysis_agent.tools.screening import screen_financial_facts


def other_signal_details(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Build details from a report's source records; unavailable values stay None."""
    p, c = report["previous_year"], report["current_year"]
    result = []
    cash_names = {
        "weak_cash_conversion",
        "cash_conversion_deterioration",
        "income_cash_flow_divergence",
    }
    for signal in report["signals"]:
        name = signal["name"]
        if name in cash_names:
            continue

        def value(year, field, sources=signal["sources"]):
            for record in sources:
                if record["fiscal_year"] == year and record["name"] == field:
                    x = record["value"]
                    return x if x is not None and math.isfinite(x) else None
            return None

        def ratio(year, numerator, denominator, metric):
            x, y = value(year, numerator), value(year, denominator)
            return None if x is None or y is None else metric(x, y)

        def positive_ratio(x, y):
            return None if y <= 0 else x / y

        def change(a, b):
            return None if a is None or b is None else b - a

        def relative(a, b):
            return None if a is None or b is None or a <= 0 else (b - a) / a

        if name in {"operating_margin_deterioration", "net_margin_deterioration"}:
            field = "operating_income" if name.startswith("operating") else "net_income"
            old = ratio(p, field, "revenue", positive_ratio)
            new = ratio(c, field, "revenue", positive_ratio)
            rule = {"operator": "lte", "threshold": -0.02, "unit": "margin_change"}
            values = {
                "previous_margin": old,
                "current_margin": new,
                "margin_change": change(old, new),
            }
        elif name == "revenue_profit_divergence":
            rule = {
                "operator": "directional",
                "description": "revenue rises and operating income or net income falls",
            }
            values = {
                f"{label}_{field}": value(year, field)
                for label, year in (("previous", p), ("current", c))
                for field in ("revenue", "operating_income", "net_income")
            }
        elif name in {"receivables_outgrow_revenue", "inventory_outgrows_revenue"}:
            field = (
                "accounts_receivable" if name.startswith("receivables") else "inventory"
            )
            balance_growth = relative(value(p, field), value(c, field))
            revenue_growth = relative(value(p, "revenue"), value(c, "revenue"))
            rule = {"operator": "gte", "threshold": 0.10, "unit": "growth_rate_gap"}
            values = {
                "balance_growth": balance_growth,
                "revenue_growth": revenue_growth,
                "growth_gap": change(revenue_growth, balance_growth),
            }
        elif name in {"low_current_ratio", "current_ratio_deterioration"}:
            old = ratio(
                p, "current_assets", "current_liabilities", calculate_current_ratio
            )
            new = ratio(
                c, "current_assets", "current_liabilities", calculate_current_ratio
            )
            if name == "low_current_ratio":
                rule = {"operator": "lt", "threshold": 1.0, "unit": "ratio"}
                values = {"current_ratio": new}
            else:
                rule = {"operator": "lte", "threshold": -0.15, "unit": "ratio_change"}
                values = {
                    "previous_ratio": old,
                    "current_ratio": new,
                    "ratio_change": change(old, new),
                }
        elif name in {"low_interest_coverage", "interest_coverage_deterioration"}:
            old = ratio(
                p, "operating_income", "interest_expense", calculate_interest_coverage
            )
            new = ratio(
                c, "operating_income", "interest_expense", calculate_interest_coverage
            )
            if name == "low_interest_coverage":
                rule = {"operator": "lt", "threshold": 3.0, "unit": "ratio"}
                values = {"current_ratio": new}
            else:
                rule = {
                    "operator": "lte",
                    "threshold": -0.25,
                    "unit": "relative_change",
                }
                values = {
                    "previous_ratio": old,
                    "current_ratio": new,
                    "relative_change": relative(old, new),
                }
        elif name == "cash_flow_debt_deterioration":

            def debt_ratio(year):
                parts = [
                    value(year, f)
                    for f in (
                        "operating_cash_flow",
                        "current_long_term_debt",
                        "noncurrent_long_term_debt",
                    )
                ]
                return (
                    None
                    if any(x is None for x in parts)
                    else calculate_cash_flow_to_debt(*parts)
                )

            old, new = debt_ratio(p), debt_ratio(c)
            rule = {"operator": "lte", "threshold": -0.20, "unit": "relative_change"}
            values = {
                "previous_ratio": old,
                "current_ratio": new,
                "relative_change": relative(old, new),
            }
        else:
            raise ValueError(f"No detail definition for signal: {name}")
        result.append({**signal, "rule": rule, "values": values})
    return result


def screen_with_details(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> dict[str, Any]:
    """Return the existing screening report with details for all 13 signals."""
    report = screen_financial_facts(facts, ticker, previous_year, current_year)
    cash = cash_flow_signal_details(
        facts, report["ticker"], previous_year, current_year
    )
    return attach_details(report, cash + other_signal_details(report))
