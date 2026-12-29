"""BC-83: with S3_SECOND_REVIEW=on, a passage that only the first model supports is reviewed by Sol before it can be used.
Off by default. Model calls are stubbed (harness of the B1 tests); no API calls."""
import copy
from types import SimpleNamespace

import pytest
from test_s3_semantic_review_b1 import MDA, NCI, P0347, REV, S04, app, doc, harness, mini_output, routing, sol_output  # noqa: F401

CHANGE = "•Total net revenues increased 3% to $37.2 billion in fiscal 2025 compared to $36.2 billion in fiscal 2024."
REASON = "Net revenues increased in 2025, driven by higher net pricing."
SEGMENT = "International segment revenues increased 9% due to new store openings."
DOCS = [doc("p0", CHANGE), doc("p1", REASON), doc("p2", SEGMENT, ["Item 7. MD&A", "Segment Information", "International"])]


def mini(*rows, status="supported"):
    """rows: (index, quote, role)."""
    return {"requirement_evaluations": [{"requirement_id": "R2", "status": status, "evidence_indices": [i for i, _, _ in rows], "reason": "stub"}],
            "links": [{"requirement_id": "R2", "evidence_index": i, "source_quote": q, "role": role, "limitation": "", "source_basis": "consolidated"}
                      for i, q, role in rows],
            "passages": {f"p{i}": {"relevance": "highly_relevant", "reason": "stub", "limitation": ""} for i, _, _ in rows}}


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(app.SECOND_REVIEW, "on")


def roles(rec):
    return {e["id"]: e["role"] for e in rec.get("scope_authorization", [])}


@pytest.mark.parametrize("value", [None, "", "off", "true", "1", "yes"])
def test_every_value_except_on_leaves_the_engine_as_it_was(harness, monkeypatch, value):  # noqa: F811
    monkeypatch.delenv(app.SECOND_REVIEW, raising=False) if value is None else monkeypatch.setenv(app.SECOND_REVIEW, value)
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((1, CHANGE, "direct")), None)
    assert calls == [app.MINI] and "second_review" not in rec and "sol" not in rec
    assert roles(rec) == {"p0": "direct"}                          # the known defect stays visible while the switch is off


@pytest.mark.parametrize("answer", [sol_output(1, CHANGE, support="none"), sol_output(1, CHANGE, support=None)])
def test_a_restated_change_is_not_authorized(harness, on, answer):  # noqa: F811
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((1, CHANGE, "direct")), answer)
    assert calls == [app.MINI, app.SOL]
    assert rec["second_review"] == {"trigger": "first_review_only", "passages": ["p0"]}
    assert ctx.causes == {} and ctx.status == "unresolved" and not any(roles(rec).values())


@pytest.mark.parametrize("support", ["direct", "partial"])
def test_a_stated_reason_is_kept_with_the_strength_the_second_review_gives(harness, on, support):  # noqa: F811
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((2, REASON, "direct")), sol_output(2, REASON, support=support))
    assert calls == [app.MINI, app.SOL] and roles(rec) == {"p1": support} and list(ctx.causes) == ["p1"]


def test_only_the_confirmed_one_of_two_passages_is_kept(harness, on):  # noqa: F811
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((1, CHANGE, "direct"), (2, REASON, "direct")), sol_output(2, REASON, support="direct"))
    assert rec["second_review"]["passages"] == ["p0", "p1"] and calls.count(app.SOL) == 1 and list(ctx.causes) == ["p1"]


def test_a_passage_the_rules_reject_anyway_costs_no_call(harness, on):  # noqa: F811
    build, calls = harness
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((3, SEGMENT, "direct")), None)
    assert calls == [app.MINI] and "second_review" not in rec and ctx.causes == {}


def test_nothing_accepted_costs_no_call(harness, on):  # noqa: F811
    build, calls = harness
    for answer in (mini((1, CHANGE, "context")), mini((2, REASON, "direct"), status="unsupported")):
        calls.clear()
        rec, _ = build("Q_REV_001", REV, DOCS, answer, None)
        assert calls == [app.MINI] and "second_review" not in rec


def test_an_existing_route_to_the_second_review_is_not_doubled(harness, on):  # noqa: F811
    build, calls = harness
    rec, _ = build("Q_REV_001", REV, DOCS, mini_output(2, REASON, source_basis="unknown"), sol_output(2, REASON))
    assert rec["routing"]["T3"] and "second_review" not in rec and calls.count(app.SOL) == 1
    calls.clear()
    rec, _ = build("Q_REV_001", REV, [doc("lead", P0347), doc("p1", S04)], mini_output(2, S04), sol_output(2, S04))
    assert rec["semantic_risk"] and "second_review" not in rec and calls.count(app.SOL) == 1    # the older rule already holds it back


def test_a_failed_second_review_authorizes_nothing(harness, on):  # noqa: F811
    build, calls = harness
    rec, _ = build("Q_REV_001", REV, DOCS, mini((2, REASON, "direct")), None, sol_error=TimeoutError("stub"))
    assert calls == [app.MINI, app.SOL] and "TimeoutError" in rec["evaluation_error"] and "scope_authorization" not in rec


def test_the_second_review_cannot_pass_a_rule(harness, on):  # noqa: F811
    build, _ = harness
    answer = sol_output(2, REASON, support="direct")
    answer["claims"].append({**answer["claims"][0], "index": 3, "quote": SEGMENT})
    rec, ctx = build("Q_REV_001", REV, DOCS, mini((2, REASON, "direct")), answer)
    assert roles(rec) == {"p1": "direct", "p2": None} and list(ctx.causes) == ["p1"]


def test_the_trial_changes_nothing(on):
    links = [{"index": 2, "quote": REASON, "support": "direct", "reason": "stub", "limitation": ""}]
    ctx = SimpleNamespace(qid="Q_REV_001", docs=DOCS, candidates=DOCS, status="supported", reason="stub", links=links, rec={"routing": {"T1": False, "T2": False, "T3": False}}, causes={},
                          scope_definitions={}, target_scope="consolidated", company={"income_statement_basis": NCI},
                          args=SimpleNamespace(fiscal_metadata={"prior": {"status": "unverified"}, "target": {"status": "unverified"}}))
    before = copy.deepcopy(vars(ctx))
    assert app.awaiting_second_review(ctx) == ["p1"] and vars(ctx) == before


def test_the_graph_uses_the_same_condition():
    ctx = SimpleNamespace(failed_evaluation=False, rec={"routing": {"T1": False, "T2": False, "T3": False}})
    assert routing.after_mini({"execution": ctx}) == "authorization"
    ctx.rec["second_review"] = {"trigger": "first_review_only", "passages": ["p1"]}
    assert routing.after_mini({"execution": ctx}) == "sol"
