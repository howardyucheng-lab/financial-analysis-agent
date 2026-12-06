"""Build traceable cash-flow screening results from validated financial facts."""

import math
from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.metrics import calculate_cash_conversion
from financial_analysis_agent.tools.provenance import source_record
from financial_analysis_agent.tools.signals import (
    cash_conversion_deterioration,
    income_cash_flow_divergence,
    weak_cash_conversion,
)


def screen_cash_flow(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Evaluate cash signals and preserve sources; expects importer-selected annual facts.

    Missing or non-finite values produce unavailable results. Duplicates,
    inconsistent units, companies, or annual period definitions are rejected.
    """
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    selected = {}
    for year in (previous_year, current_year):
        for name in ("net_income", "operating_cash_flow"):
            matches = [
                fact
                for fact in facts
                if fact.ticker == ticker and fact.fiscal_year == year and fact.name == name
            ]
            if len(matches) > 1:
                raise ValueError(f"Duplicate fact: {ticker} {year} {name}")
            if matches:
                selected[(year, name)] = matches[0]
    if any(fact.unit != "USD" for fact in selected.values()):
        raise ValueError("Cash flow facts must use USD")
    if len({fact.cik for fact in selected.values()}) > 1:
        raise ValueError("Inconsistent company identifiers")
    for year in (previous_year, current_year):
        periods = {
            (fact.period_start, fact.period_end)
            for (fact_year, _), fact in selected.items()
            if fact_year == year
        }
        if len(periods) > 1 or any(start is None for start, _ in periods):
            raise ValueError(f"Inconsistent annual periods for {year}")

    def build(name, keys, calculate):
        records = [selected.get(key) for key in keys]
        missing = [
            f"{year}:{field}"
            for (year, field), fact in zip(keys, records, strict=True)
            if fact is None
        ]
        result = None if missing else calculate(*[fact.value for fact in records])
        status = "unavailable" if result is None else ("triggered" if result else "not_triggered")
        return {
            "name": name,
            "status": status,
            "previous_year": previous_year,
            "current_year": current_year,
            "sources": [source_record(fact) for fact in records if fact is not None],
            "missing": missing,
            "reason": ("missing facts" if missing else "invalid or unavailable inputs")
            if result is None
            else None,
        }

    previous_income = (previous_year, "net_income")
    current_income = (current_year, "net_income")
    previous_cash = (previous_year, "operating_cash_flow")
    current_cash = (current_year, "operating_cash_flow")

    def ratio_change(
        previous_cash_value, previous_income_value, current_cash_value, current_income_value
    ):
        values = (
            previous_cash_value,
            previous_income_value,
            current_cash_value,
            current_income_value,
        )
        if not all(math.isfinite(value) for value in values):
            return None
        previous_ratio = calculate_cash_conversion(previous_cash_value, previous_income_value)
        current_ratio = calculate_cash_conversion(current_cash_value, current_income_value)
        return cash_conversion_deterioration(previous_ratio, current_ratio)

    return [
        build("weak_cash_conversion", [current_cash, current_income], weak_cash_conversion),
        build(
            "cash_conversion_deterioration",
            [previous_cash, previous_income, current_cash, current_income],
            ratio_change,
        ),
        build(
            "income_cash_flow_divergence",
            [previous_income, current_income, previous_cash, current_cash],
            income_cash_flow_divergence,
        ),
    ]
