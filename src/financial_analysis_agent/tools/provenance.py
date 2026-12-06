"""Helpers for finding financial facts and retaining their source context."""

from collections.abc import Sequence

from financial_analysis_agent.ingestion import FinancialFact


def find_fact(facts: Sequence[FinancialFact], ticker: str, year: int, name: str) -> FinancialFact:
    """Return the unique matching fact; reject both missing and ambiguous matches."""
    matches = [
        fact
        for fact in facts
        if fact.ticker == ticker and fact.fiscal_year == year and fact.name == name
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one match for {ticker} {year} {name}, found {len(matches)}"
        )
    return matches[0]


def source_record(fact: FinancialFact) -> dict:
    """Keep the value and SEC dataset provenance for later review."""
    return {
        "ticker": fact.ticker,
        "fiscal_year": fact.fiscal_year,
        "name": fact.name,
        "value": fact.value,
        "unit": fact.unit,
        "period_start": fact.period_start,
        "period_end": fact.period_end,
        "accession": fact.accession,
        "filed": fact.filed,
        "source_url": fact.source_url,
    }
