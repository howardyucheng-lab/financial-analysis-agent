"""Build traceable results for the initial profitability screening rules."""

from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.metrics import calculate_net_margin, calculate_operating_margin
from financial_analysis_agent.tools.provenance import source_record
from financial_analysis_agent.tools.signals import (
    net_margin_deterioration,
    operating_margin_deterioration,
    revenue_profit_divergence,
)


def _status(result: bool | None) -> str:
    if result is None:
        return "unavailable"
    return "triggered" if result else "not_triggered"


def screen_profitability(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> list[dict[str, Any]]:
    """Screen three rules from selected facts, keeping the source of each input.

    Missing facts make affected signals unavailable. Duplicate facts, mismatched
    units or inconsistent period ends are rejected rather than silently selected.
    This adapter expects facts already validated and selected by the SEC importer.
    """
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    selected = {}
    for year in (previous_year, current_year):
        for name in ("revenue", "operating_income", "net_income"):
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
        raise ValueError("Profitability facts must use USD")
    for year in (previous_year, current_year):
        ends = {fact.period_end for (y, _), fact in selected.items() if y == year}
        if len(ends) > 1:
            raise ValueError(f"Inconsistent period ends for {year}")

    def get(year: int, name: str) -> FinancialFact | None:
        return selected.get((year, name))

    def build(name: str, needed: list[tuple[int, str]], calculate) -> dict[str, Any]:
        relevant = [get(year, field) for year, field in needed]
        missing = [
            f"{year}:{field}"
            for (year, field), fact in zip(needed, relevant, strict=True)
            if fact is None
        ]
        result = None if missing else calculate(*[fact.value for fact in relevant])
        return {
            "name": name,
            "status": _status(result),
            "previous_year": previous_year,
            "current_year": current_year,
            "sources": [source_record(fact) for fact in relevant if fact is not None],
            "missing": missing,
        }

    def margin_signal(
        previous_revenue, current_revenue, previous_income, current_income, metric, rule
    ):
        if previous_revenue <= 0 or current_revenue <= 0:
            return None
        return rule(
            metric(previous_income, previous_revenue), metric(current_income, current_revenue)
        )

    years = (previous_year, current_year)
    revenue = [(year, "revenue") for year in years]
    operating = [(year, "operating_income") for year in years]
    net = [(year, "net_income") for year in years]
    return [
        build(
            "operating_margin_deterioration",
            revenue + operating,
            lambda pr, cr, pi, ci: margin_signal(
                pr, cr, pi, ci, calculate_operating_margin, operating_margin_deterioration
            ),
        ),
        build(
            "net_margin_deterioration",
            revenue + net,
            lambda pr, cr, pi, ci: margin_signal(
                pr, cr, pi, ci, calculate_net_margin, net_margin_deterioration
            ),
        ),
        build("revenue_profit_divergence", revenue + operating + net, revenue_profit_divergence),
    ]
