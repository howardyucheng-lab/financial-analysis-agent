import json
import runpy
from pathlib import Path
from types import SimpleNamespace

import pytest

from financial_analysis_agent.agent.planner import plan_investigation
from financial_analysis_agent.agent.graph import build_graph


def bank():
    path = Path(__file__).resolve().parents[1] / "docs" / "investigation-directions.json"
    return json.loads(path.read_text(encoding="utf-8"))["signals"]


def state(*signals):
    return {
        "ticker": "SBUX", "previous_year": 2024, "current_year": 2025,
        "analysis_goal": "earnings_quality", "data_check": {"status": "partial", "limitations": []},
        "screening_report": {"signals": list(signals)},
    }


def signal(name, status, missing=None):
    return {"name": name, "status": status, "rule": {}, "values": {}, "missing": missing or []}


def test_triggered_and_unavailable_signals_keep_required_questions_and_gaps():
    captured = []
    sample = state(signal("inventory_outgrows_revenue", "triggered"),
                   signal("low_current_ratio", "unavailable", ["2025:current_assets"]))

    def generate(payload):
        captured.append(payload)
        return {"items": []}

    plan = plan_investigation(sample, generate, question_bank=bank())["investigation_plan"]
    assert [item["question_id"] for item in plan["items"]] == [
        "inv_cause", "inv_cash_flow", "inv_write_down"
    ]
    assert all(item["mandatory"] for item in plan["items"])
    assert len(captured[0]["mandatory_questions"]) == 3
    assert plan["unavailable_signals"] == [{"signal_id": "low_current_ratio", "missing": ["2025:current_assets"]}]


def test_generation_failure_and_exact_duplicates_do_not_remove_mandatory_items():
    sample = state(signal("inventory_outgrows_revenue", "triggered"))

    def fail(_):
        raise RuntimeError("unavailable")

    failed = plan_investigation(sample, fail, question_bank=bank())["investigation_plan"]
    assert len(failed["items"]) == 3
    assert failed["supplement_generation_status"] == "failed"
    assert failed["supplement_generation_error"] == "RuntimeError"

    def duplicate(payload):
        question = payload["mandatory_questions"][0]["question"]
        return {"items": [{"question": question, "signal_names": ["inventory_outgrows_revenue"], "reason": "Repeated."}]}

    plan = plan_investigation(sample, duplicate, question_bank=bank())["investigation_plan"]
    assert len(plan["items"]) == 3


def test_multiple_triggered_signals_and_missing_bank_entries():
    sample = state(signal("inventory_outgrows_revenue", "triggered"),
                   signal("low_current_ratio", "triggered"),
                   signal("net_margin_deterioration", "not_triggered"))
    plan = plan_investigation(sample, lambda _: {"items": []}, question_bank=bank())["investigation_plan"]
    assert len(plan["items"]) == 6
    assert {item["signal_names"][0] for item in plan["items"]} == {"inventory_outgrows_revenue", "low_current_ratio"}
    with pytest.raises(ValueError, match="No mandatory questions"):
        plan_investigation(sample, lambda _: {"items": []}, question_bank={})


def test_graph_routes_triggered_questions_to_rag():
    root = Path(__file__).resolve().parent
    fixtures = runpy.run_path(str(root / "test_working_capital_screening.py"))
    graph_fixtures = runpy.run_path(str(root / "test_agent_graph.py"))
    facts = fixtures["facts"].__wrapped__()
    client = graph_fixtures["FakeClient"](SimpleNamespace(facts=tuple(facts), missing=()))
    requested = []

    def rag_runner(question, ticker, cutoff):
        requested.append((question, ticker, cutoff))
        return {"evidence": [], "answer": {"claims": [], "open_questions": []}}

    graph = build_graph(client, generate_plan=lambda _: {"items": []},
                        rag_runner=rag_runner, question_bank=bank())
    result = graph.invoke({**graph_fixtures["REQUEST"], "ticker": "TEST"})
    inventory = [row for row in result["investigation_plan"]["items"]
                 if row["signal_names"] == ["inventory_outgrows_revenue"]]
    assert [row["question_id"] for row in inventory] == [
        "inv_cause", "inv_cash_flow", "inv_write_down"
    ]
    assert all(any(question == row["question"] for question, _, _ in requested)
               for row in inventory)
