"""BC-88, step 2: with S3_SECOND_REVIEW=on the net margin question asks for an explanation of net margin itself. Off by default.
Model calls are stubbed (harness of the B1 tests); no API calls."""
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_s3_second_review import on, roles  # noqa: F401
from test_s3_semantic_review_b1 import MDA, app, doc, harness, mini_output, sol_output  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
BANK = json.loads(app.QUESTION_BANK.read_text(encoding="utf-8"))["questions"]
NEW = app.DIRECT_REQUIREMENT["Q_NPM_001"]
REVENUE = "Total net revenues increased 3% to $37.2 billion in fiscal 2025 compared to $36.2 billion in fiscal 2024."


def asked(qid, bank=BANK):
    """The requirements the engine works with, before any model call."""
    ctx = app.question_context(qid, bank[qid], {"requirements": {}, "validated_facts": []}, [], None, None,
                               SimpleNamespace(prior="2024-09-29", current="2025-09-28"), {})
    app.question_r1(ctx)
    return ctx.reqs, ctx.r2


@pytest.mark.parametrize("value", [None, "", "off", "true", "1", "yes"])
def test_every_value_except_on_keeps_the_question_bank(monkeypatch, value):
    monkeypatch.delenv(app.SECOND_REVIEW, raising=False) if value is None else monkeypatch.setenv(app.SECOND_REVIEW, value)
    reqs, r2 = asked("Q_NPM_001")
    assert reqs == BANK["Q_NPM_001"]["required_evidence"] and "its calculation inputs" in r2["description"]


def test_on_changes_one_text_of_one_question(on, monkeypatch):  # noqa: F811
    before = copy.deepcopy(BANK)
    changed = {}
    for qid in [q for q in BANK if q != "Q_OCF_003" and BANK[q].get("required_evidence")]:      # Q_OCF_003 has no requirement of this kind
        reqs, r2 = asked(qid)
        assert r2 in reqs
        changed.update({(qid, r["requirement_id"]): r["description"] for r, old in zip(reqs, BANK[qid]["required_evidence"], strict=True) if r != old})
    assert changed == {("Q_NPM_001", "R2"): NEW} and BANK == before                               # the bank itself is not touched


def test_the_text_is_the_one_that_was_checked():
    frozen = ROOT / "docs/S3-simplified-mvp/experiments/v1.2-net-margin-attribution/FREEZE.json"
    assert json.loads(frozen.read_text(encoding="utf-8"))["requirement_new"] == NEW


def test_the_text_reaches_both_reviews(on):  # noqa: F811
    _, r2 = asked("Q_NPM_001")
    ctx = SimpleNamespace(r2=r2, qid="Q_NPM_001", rows=[], r1_status="Pass", question=BANK["Q_NPM_001"], candidates=[doc("p0", REVENUE)], rec={})
    app.question_review_setup(ctx)
    assert ctx.inputs["required_evidence"] == [{"requirement_id": "R2", "description": NEW}] and ctx.descriptions == NEW


@pytest.mark.parametrize("support, basis", [("none", "consolidated_net_revenues"), (None, "consolidated_net_revenues")])
def test_a_refused_revenue_passage_leaves_nothing_for_the_final_answer(harness, on, support, basis):  # noqa: F811
    build, calls = harness
    rec, ctx = build("Q_NPM_001", NEW, [doc("p0", REVENUE, MDA)], mini_output(1, REVENUE, "unknown"), sol_output(1, REVENUE, support=support, basis=basis, target=basis))
    assert calls == [app.MINI, app.SOL] and ctx.causes == {} and not any(roles(rec).values()) and not app_needs_final(ctx)


def app_needs_final(ctx):
    from s3_workflow.routing import needs_final
    return needs_final(ctx)
