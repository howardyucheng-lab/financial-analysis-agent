from types import SimpleNamespace

import pytest

from financial_analysis_agent.agent.graph import build_graph
from financial_analysis_agent.ingestion.sec import FinancialFact, MissingFact

REQUEST = {
    "ticker": " sbux ",
    "previous_year": 2024,
    "current_year": 2025,
    "analysis_goal": "earnings_quality",
    "filed_on_or_before": "2025-11-14",
}
GAP = MissingFact(
    fiscal_year=2024,
    name="operating_cash_flow",
    concept="NetCashProvidedByUsedInOperatingActivities",
    reason="Synthetic missing fact",
)


EXAMPLE_FACT = FinancialFact(
    company="Synthetic example",
    ticker="SBUX",
    cik="0000829224",
    fiscal_year=2025,
    period_start="2024-09-30",
    period_end="2025-09-28",
    name="revenue",
    concept="Revenues",
    value=100,
    unit="USD",
    accession="synthetic-filing",
    filed="2025-11-14",
    source_url="https://example.com/synthetic-filing",
)


class FakeClient:
    def __init__(self, result):
        self.result = result
        self.calls = []

    def annual_facts_partial(self, ticker, years, *, filed_on_or_before):
        self.calls.append((ticker, years, filed_on_or_before))
        return self.result


@pytest.mark.parametrize(
    ("facts", "missing", "expected"),
    [
        ((EXAMPLE_FACT,), (), "ready"),
        ((EXAMPLE_FACT,), (GAP,), "partial"),
        ((), (GAP,), "blocked"),
        ((), (), "blocked"),
    ],
)
def test_valid_requests_reach_data_check(facts, missing, expected):
    imported = SimpleNamespace(facts=facts, missing=missing)
    client = FakeClient(imported)
    result = build_graph(client).invoke(REQUEST.copy())

    assert result["scope_check"]["status"] == "ready"
    assert client.calls == [("SBUX", (2024, 2025), "2025-11-14")]
    assert result["import_result"] == imported
    assert result["data_check"]["status"] == expected
    assert result["data_check"]["missing_data"] == (
        ["2024:operating_cash_flow"] if missing else []
    )

    if expected == "blocked":
        assert "screening_report" not in result
    else:
        report = result["screening_report"]
        assert report["ticker"] == "SBUX"
        assert len(report["signals"]) == 13
        if expected == "partial":
            signal = next(
                item for item in report["signals"]
                if item["name"] == "cash_conversion_deterioration"
            )
            assert signal["status"] == "unavailable"
            assert "2024:operating_cash_flow" in signal["missing"]


def test_invalid_scope_skips_import_and_data_check():
    client = FakeClient(None)
    result = build_graph(client).invoke({**REQUEST, "previous_year": 2025})

    assert result["scope_check"]["status"] == "blocked"
    assert result["scope_check"]["reasons"]
    assert client.calls == []
    assert "import_result" not in result
    assert "data_check" not in result
    assert "screening_report" not in result


def test_planner_writes_nonempty_plan_and_skips_blocked_requests():
    item = {
        "question": "Can we locate both years of operating cash flow and net income?",
        "signal_names": ["cash_conversion_deterioration"],
        "reason": "The screening inputs for the comparison are missing.",
    }
    calls = []

    def generate_plan(payload):
        calls.append(payload)
        return {"items": [item]}

    imported = SimpleNamespace(facts=(EXAMPLE_FACT,), missing=(GAP,))
    graph = build_graph(FakeClient(imported), generate_plan=generate_plan)
    result = graph.invoke(REQUEST.copy())
    assert result["investigation_plan"] == {"items": [item]}
    assert len(calls[0]["signals"]) == 13
    assert calls[0]["data_status"] == "partial"

    blocked_scope = graph.invoke({**REQUEST, "previous_year": 2025})
    assert "investigation_plan" not in blocked_scope

    empty = SimpleNamespace(facts=(), missing=(GAP,))
    blocked_data = build_graph(FakeClient(empty), generate_plan=generate_plan).invoke(REQUEST.copy())
    assert blocked_data["data_check"]["status"] == "blocked"
    assert "investigation_plan" not in blocked_data
    assert len(calls) == 1
