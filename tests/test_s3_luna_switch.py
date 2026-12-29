"""AI-391: with S3_LUNA=on Luna replaces Mini as the first model (assessment of the passages, answer text). Off by default.
Prompts, schemas, limits and the second model stay the same. Model calls are stubbed; no API calls."""
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_s3_second_review import CHANGE, DOCS, REASON, mini
from test_s3_semantic_review_b1 import REV, app, harness, sol_output  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
import s3_acceptance_budget as budget  # noqa: E402
import s3_delivery_report  # noqa: E402
import s3_presentation  # noqa: E402
import s3_report_composer as composer  # noqa: E402

MODEL = "gpt-6-luna"


@pytest.mark.parametrize("value", [None, "", "off", "true", "1", "yes", "luna"])
def test_every_value_except_on_keeps_mini(harness, monkeypatch, value):  # noqa: F811
    monkeypatch.delenv(app.USE_LUNA, raising=False) if value is None else monkeypatch.setenv(app.USE_LUNA, value)
    build, calls = harness
    rec, _ = build("Q_REV_001", REV, DOCS, mini((1, CHANGE, "direct")), None)
    assert calls == [app.MINI] and "first_model" not in rec


def test_luna_assesses_first_and_sol_stays_the_second_model(harness, monkeypatch):  # noqa: F811
    for name in (app.USE_LUNA, app.SECOND_REVIEW):
        monkeypatch.setenv(name, "on")
    build, calls = harness
    rec, _ = build("Q_REV_001", REV, DOCS, mini((2, REASON, "direct"), status="partial"), sol_output(2, REASON))
    assert calls == [MODEL, app.SOL] and rec["first_model"] == MODEL and rec["mini"]["parsed"] and rec["sol"]["parsed"]


@pytest.mark.parametrize("value, model", [("", "gpt-5.4-mini-2026-03-17"), ("on", MODEL)])
def test_the_same_model_writes_the_answer_with_the_same_request(monkeypatch, value, model):
    monkeypatch.setenv(app.USE_LUNA, value)
    seen = []
    monkeypatch.setattr(app, "invoke", lambda *a: seen.append(a) or {"claims": [], "open_questions": []})
    rec = {}
    app.question_final(SimpleNamespace(args=SimpleNamespace(fiscal_metadata={}), question={"question": "why"}, numeric={"items": []}, evidence=[],
                                       registry={}, r1_ids=[], status="supported", causes={}, rec=rec))
    (used, effort, limit, schema, prompt, *_), = seen
    assert (used, effort, limit, schema, prompt) == (model, "none", 2600, app.EvidenceAnswer, app.FINAL) and rec.get("first_model") == (MODEL if value else None)


# ---- the spending gate
def test_the_gate_knows_the_price_of_luna(tmp_path):
    import httpx
    ledger = budget.Ledger(tmp_path / "l.sqlite", limit=5_000_000)  # USD 0.005
    usage = {"prompt_tokens": 10_000, "completion_tokens": 400, "prompt_tokens_details": {"cached_tokens": 2_000}}

    def ask(model, cap):
        request = httpx.Request("POST", "https://api.openai.com/v1/chat/completions", json={"model": model, "max_completion_tokens": cap, "messages": []})
        budget.gated_send(lambda client, r, **kw: httpx.Response(200, json={"usage": usage}, request=r), ledger, "test", None, request)
        return ledger_rows()[-1]

    def ledger_rows():
        import sqlite3
        db = sqlite3.connect(tmp_path / "l.sqlite")
        try:
            return db.execute("SELECT model,reserved,charged,status FROM calls ORDER BY id").fetchall()
        finally:
            db.close()
    model, reserved, charged, status = ask(MODEL, 2600)
    published = 8_000 * 100 + 2_000 * 10 + 400 * 500  # USD 0.10, 0.01 and 0.50 per million tokens
    assert (model, status) == (MODEL, "settled") and published <= charged <= published * 1.25 and reserved >= 2600 * 500
    with pytest.raises(budget.BudgetStop):
        ask(MODEL, 9_000)                                         # could pass the limit
    with pytest.raises(budget.BudgetStop):
        ask("gpt-6-other", 10)                                    # no price, no call


def test_every_model_of_the_engine_has_a_price():
    assert {app.MINI, app.LUNA, app.SOL, app.EMBED} <= set(budget.RATES)


# ---- what the reports say
RECORD = {"mini": {"parsed": {"passages": {"p1": {"relevance": "highly_relevant", "reason": "r", "limitation": ""}},
                              "links": [{"requirement_id": "R2", "evidence_index": 1, "source_quote": REASON, "role": "direct"}]}},
          "sol": {"parsed": {"claims": [{"index": 1, "quote": REASON, "support": "direct"}]}},
          "candidates": [{"id": "p1", "text": REASON, "source_url": "https://example.test/#p1", "section_path": ["Item 7"]}]}


@pytest.mark.parametrize("extra, name", [({}, "MINI"), ({"first_model": MODEL}, "LUNA")])
def test_reports_name_the_model_that_was_used(extra, name):
    from s3_ui import decision_trace, presentation
    record = {**RECORD, **extra}
    rows = composer.observations(record)
    assert [composer.stage_label(r["stage"], r) for r in rows] == [name, "SOL"] and all(("model_label" in r) == (name == "LUNA" and r["stage"] == "mini") for r in rows)
    card, = composer.evidence_cards(record, rows)
    assert presentation.candidate_view(card)["judgements"] == [f"{name}: direct", "SOL: direct"]
    question = {"authorized_explanations": [], "limitations_follow_up": {"untraceable_saved_claims": [], "open_questions": []},
                "model_review": {"mini": {"reason": "a"}, "sol": {"reason": "b"}}, **composer.named_model(record)}
    assert [x[0] for x in s3_presentation.model_text(question)] == [f"{name} review", "SOL review"]
    step = decision_trace.evidence_steps(decision_trace._evidence(record)[0], name)[1]
    assert step[0] == f"{name} Initial Assessment"


@pytest.mark.parametrize("extra, title, actor", [({}, "MINI Initial Assessment", "AI · gpt-5.4-mini"), ({"first_model": MODEL}, "LUNA Initial Assessment", "AI · gpt-6-luna")])
def test_the_decision_trace_names_the_model_that_was_used(tmp_path, extra, title, actor):
    from s3_ui import decision_trace
    (tmp_path / "Q_REV_001.json").write_text(json.dumps({**RECORD, **extra}), encoding="utf-8")
    trace = decision_trace.build(tmp_path, {}, {"question_id": "Q_REV_001"})
    assert (trace.stages[1].title, trace.stages[1].actor, trace.first) == (title, actor, title.split()[0]) and decision_trace._HEAD["mini"][0] == "MINI Initial Assessment"


def test_the_technical_report_uses_the_price_of_the_model():
    text = Path(s3_delivery_report.__file__).read_text(encoding="utf-8")
    assert '(.1,.5,.01,.125) if d.get("first_model")=="gpt-6-luna"' in text and app.LUNA == MODEL


def test_the_three_company_test_uses_the_switches_of_the_release():
    path = ROOT / "docs/S3-simplified-mvp/experiments/v1.2-three-company-test/run_test.py"
    spec = importlib.util.spec_from_file_location("three_company_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.SWITCHES == dict.fromkeys(("S3_STATEMENT_FALLBACK", "S3_REPORT_VIEW", "S3_SECOND_REVIEW", "S3_RETRIEVAL_F", app.measure_check.SWITCH, app.USE_LUNA), "on") | {"S3_REPORT_VIEW": "four"}
