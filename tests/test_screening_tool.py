import pytest

from financial_analysis_agent.tools import screening_tool


def test_complete_report_contract(monkeypatch):
    report = {"counts": {"unavailable": 0}, "signals": [{"name": "example"}]}
    monkeypatch.setattr(screening_tool, "screen_financial_facts", lambda *args: report)
    result = screening_tool.run_screening_tool([], "TEST", 2024, 2025)
    assert result == {"status": "ok", "data": report, "error": None}


def test_missing_data_retains_all_unavailable_signals():
    result = screening_tool.run_screening_tool([], "TEST", 2024, 2025)
    assert result["status"] == "partial"
    assert result["data"]["counts"]["unavailable"] == 13
    assert len(result["data"]["signals"]) == 13
    assert all(signal["status"] == "unavailable" for signal in result["data"]["signals"])


def test_invalid_year_returns_clear_error():
    result = screening_tool.run_screening_tool([], "TEST", 2025, 2024)
    assert result["status"] == "error"
    assert result["data"] is None
    assert result["error"] == "previous_year must be before current_year"


def test_unexpected_failure_is_not_hidden(monkeypatch):
    def fail(*args):
        raise RuntimeError("unexpected failure")

    monkeypatch.setattr(screening_tool, "screen_financial_facts", fail)
    with pytest.raises(RuntimeError, match="unexpected failure"):
        screening_tool.run_screening_tool([], "TEST", 2024, 2025)
