"""Build traceable working-capital screening results from selected SEC facts."""

from collections.abc import Sequence
from datetime import date
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.provenance import source_record
from financial_analysis_agent.tools.signals import (
    inventory_outgrows_revenue,
    receivables_outgrow_revenue,
)


def screen_working_capital(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Screen two rules using importer-selected facts; preserve their provenance.

    Missing facts make affected signals unavailable. Ambiguous or incompatible
    selected facts raise ValueError for review. This does not choose filings.
    """
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    selected = {}
    for year in (previous_year, current_year):
        for name in ("revenue", "accounts_receivable", "inventory"):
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
        raise ValueError("Working-capital facts must use USD")
    if len({fact.cik for fact in selected.values()}) > 1:
        raise ValueError("Inconsistent company identifiers")
    for year in (previous_year, current_year):
        records = [fact for (fact_year, _), fact in selected.items() if fact_year == year]
        if len({fact.period_end for fact in records}) > 1:
            raise ValueError(f"Inconsistent period ends for {year}")
        for fact in records:
            if fact.name == "revenue":
                if fact.period_start is None:
                    raise ValueError(f"Missing revenue period start for {year}")
                days = (
                    date.fromisoformat(fact.period_end) - date.fromisoformat(fact.period_start)
                ).days
                if not 330 <= days <= 380:
                    raise ValueError(f"Revenue period is not annual for {year}")
            elif fact.period_start is not None:
                raise ValueError(f"Balance-sheet fact must be point-in-time for {year}")

    def build(name, balance_name, calculate):
        keys = [
            (previous_year, balance_name),
            (current_year, balance_name),
            (previous_year, "revenue"),
            (current_year, "revenue"),
        ]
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

    return [
        build("receivables_outgrow_revenue", "accounts_receivable", receivables_outgrow_revenue),
        build("inventory_outgrows_revenue", "inventory", inventory_outgrows_revenue),
    ]
