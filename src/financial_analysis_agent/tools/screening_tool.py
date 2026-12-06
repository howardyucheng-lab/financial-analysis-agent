"""Application-facing contract for the financial screening capability."""

from collections.abc import Sequence
from typing import Any

from financial_analysis_agent.ingestion import FinancialFact
from financial_analysis_agent.tools.screening import screen_financial_facts


def screening_status(report: dict[str, Any]) -> str:
    """Classify data completeness, not the company's financial health."""
    if report["counts"]["unavailable"] == 0:
        return "ok"
    return "partial"


def run_screening_tool(
    facts: Sequence[FinancialFact], ticker: str, previous_year: int, current_year: int
) -> dict[str, Any]:
    """Screen already-selected facts, returning an explicit response contract.

    ValueError indicates invalid or inconsistent input. Other exceptions are
    not hidden and must be handled by the caller or application boundary.
    """
    try:
        report = screen_financial_facts(facts, ticker, previous_year, current_year)
    except ValueError as error:
        return {"status": "error", "data": None, "error": str(error)}
    return {"status": screening_status(report), "data": report, "error": None}
