"""Combine the five financial screening groups into one traceable result."""

from collections import Counter
from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.cash_flow_screening import screen_cash_flow
from financial_analysis_agent.tools.debt_screening import screen_debt_coverage
from financial_analysis_agent.tools.liquidity_screening import screen_liquidity
from financial_analysis_agent.tools.profitability_screening import screen_profitability
from financial_analysis_agent.tools.working_capital_screening import screen_working_capital


def screen_financial_facts(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> dict[str, Any]:
    """Combine 13 signals from importer-selected facts, preserving source records.

    The caller is responsible for SEC filing selection and point-in-time policy.
    Inconsistent selected company identifiers or period ends fail before screening.
    """
    ticker = ticker.strip().upper()
    if not ticker:
        raise ValueError("ticker must not be empty")
    if previous_year >= current_year:
        raise ValueError("previous_year must be before current_year")
    relevant = [
        fact
        for fact in facts
        if fact.ticker == ticker and fact.fiscal_year in (previous_year, current_year)
    ]
    if len({fact.cik for fact in relevant}) > 1:
        raise ValueError("Inconsistent company identifiers")
    for year in (previous_year, current_year):
        ends = {fact.period_end for fact in relevant if fact.fiscal_year == year}
        if len(ends) > 1:
            raise ValueError(f"Inconsistent period ends for {year}")
    groups = (
        screen_profitability,
        screen_cash_flow,
        screen_working_capital,
        screen_liquidity,
        screen_debt_coverage,
    )
    signals = []
    for group in groups:
        signals.extend(group(relevant, ticker, previous_year, current_year))
    names = [signal["name"] for signal in signals]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate signal names")
    counts = Counter(signal["status"] for signal in signals)
    if set(counts) - {"triggered", "not_triggered", "unavailable"}:
        raise ValueError("Unexpected signal status")
    return {
        "ticker": ticker,
        "previous_year": previous_year,
        "current_year": current_year,
        "signals": signals,
        "counts": {
            status: counts[status] for status in ("triggered", "not_triggered", "unavailable")
        },
    }
