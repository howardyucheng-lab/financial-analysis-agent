"""Build traceable current-ratio screening results from selected SEC facts."""

import math
from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.metrics import calculate_current_ratio
from financial_analysis_agent.tools.provenance import source_record
from financial_analysis_agent.tools.signals import current_ratio_deterioration, low_current_ratio


def screen_liquidity(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Screen selected point-in-time facts; missing facts make affected signals unavailable.

    Reject ambiguous facts, mismatched companies, units, or period definitions.
    Fiscal-year and filing selection remain the SEC importer's responsibility.
    """
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    selected = {}
    for year in (previous_year, current_year):
        for name in ("current_assets", "current_liabilities"):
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
        raise ValueError("Liquidity facts must use USD")
    if len({fact.cik for fact in selected.values()}) > 1:
        raise ValueError("Inconsistent company identifiers")
    if any(fact.period_start is not None for fact in selected.values()):
        raise ValueError("Liquidity balance-sheet facts must be point-in-time")
    for year in (previous_year, current_year):
        ends = {fact.period_end for (fact_year, _), fact in selected.items() if fact_year == year}
        if len(ends) > 1:
            raise ValueError(f"Inconsistent period ends for {year}")

    def build(name, keys, calculate):
        records = [selected.get(key) for key in keys]
        missing = [
            f"{year}:{field}"
            for (year, field), fact in zip(keys, records, strict=True)
            if fact is None
        ]
        invalid = any(
            fact is not None and (fact.value is None or not math.isfinite(fact.value))
            for fact in records
        )
        result = None if missing or invalid else calculate(*[fact.value for fact in records])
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

    previous_assets = (previous_year, "current_assets")
    previous_liabilities = (previous_year, "current_liabilities")
    current_assets = (current_year, "current_assets")
    current_liabilities = (current_year, "current_liabilities")

    def deterioration(
        previous_assets_value,
        previous_liabilities_value,
        current_assets_value,
        current_liabilities_value,
    ):
        previous_ratio = calculate_current_ratio(previous_assets_value, previous_liabilities_value)
        current_ratio = calculate_current_ratio(current_assets_value, current_liabilities_value)
        return current_ratio_deterioration(previous_ratio, current_ratio)

    return [
        build("low_current_ratio", [current_assets, current_liabilities], low_current_ratio),
        build(
            "current_ratio_deterioration",
            [previous_assets, previous_liabilities, current_assets, current_liabilities],
            deterioration,
        ),
    ]
