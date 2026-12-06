"""Build traceable debt-coverage screening results from selected SEC facts."""

import math
from collections.abc import Sequence
from datetime import date
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.metrics import (
    calculate_cash_flow_to_debt,
    calculate_interest_coverage,
)
from financial_analysis_agent.tools.provenance import source_record
from financial_analysis_agent.tools.signals import (
    cash_flow_debt_deterioration,
    interest_coverage_deterioration,
    low_interest_coverage,
)


def screen_debt_coverage(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Evaluate three rules from importer-selected annual and period-end facts.

    Missing or invalid numeric values make affected rules unavailable; ambiguous
    or incompatible facts raise ValueError. The SEC importer selects filings.
    """
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    flow_names = ("operating_income", "interest_expense", "operating_cash_flow")
    balance_names = ("current_long_term_debt", "noncurrent_long_term_debt")
    selected = {}
    for year in (previous_year, current_year):
        for name in flow_names + balance_names:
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
        raise ValueError("Debt-coverage facts must use USD")
    if len({fact.cik for fact in selected.values()}) > 1:
        raise ValueError("Inconsistent company identifiers")
    for year in (previous_year, current_year):
        records = [fact for (fact_year, _), fact in selected.items() if fact_year == year]
        if len({fact.period_end for fact in records}) > 1:
            raise ValueError(f"Inconsistent period ends for {year}")
        starts = set()
        for fact in records:
            if fact.name in flow_names:
                if fact.period_start is None:
                    raise ValueError(f"Missing annual period start for {year}")
                start = date.fromisoformat(fact.period_start)
                end = date.fromisoformat(fact.period_end)
                if not 330 <= (end - start).days <= 380:
                    raise ValueError(f"Flow period is not annual for {year}")
                starts.add(fact.period_start)
            elif fact.period_start is not None:
                raise ValueError(f"Debt balance must be point-in-time for {year}")
        if len(starts) > 1:
            raise ValueError(f"Inconsistent annual period starts for {year}")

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

    def interest_change(previous_income, previous_interest, current_income, current_interest):
        return interest_coverage_deterioration(
            calculate_interest_coverage(previous_income, previous_interest),
            calculate_interest_coverage(current_income, current_interest),
        )

    def debt_change(
        previous_cash, previous_short, previous_long, current_cash, current_short, current_long
    ):
        return cash_flow_debt_deterioration(
            calculate_cash_flow_to_debt(previous_cash, previous_short, previous_long),
            calculate_cash_flow_to_debt(current_cash, current_short, current_long),
        )

    p, c = previous_year, current_year
    return [
        build(
            "low_interest_coverage",
            [(c, "operating_income"), (c, "interest_expense")],
            low_interest_coverage,
        ),
        build(
            "interest_coverage_deterioration",
            [
                (p, "operating_income"),
                (p, "interest_expense"),
                (c, "operating_income"),
                (c, "interest_expense"),
            ],
            interest_change,
        ),
        build(
            "cash_flow_debt_deterioration",
            [
                (p, "operating_cash_flow"),
                (p, "current_long_term_debt"),
                (p, "noncurrent_long_term_debt"),
                (c, "operating_cash_flow"),
                (c, "current_long_term_debt"),
                (c, "noncurrent_long_term_debt"),
            ],
            debt_change,
        ),
    ]
