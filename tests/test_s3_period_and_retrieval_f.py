"""BC-87: which year a sentence is about is decided by Sol once it knows the years (S3_SECOND_REVIEW=on); Python excludes explicit conflicts.
Also the retrieval configuration F (S3_RETRIEVAL_F=on). Both are off by default. Model and embedding calls are stubbed."""
import copy
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import s3_authorization_recheck as recheck
from test_s3_second_review import mini, on, roles  # noqa: F401
from test_s3_semantic_review_b1 import MDA, REV, app, doc, harness, sol_output  # noqa: F401

YEARS = {"target": {"fiscal_year": 2025, "period_end": "2025-09-28", "status": "verified", "issue": None},
         "prior": {"fiscal_year": 2024, "period_end": "2024-09-29", "status": "verified", "issue": None}}
TOLD = {"target": {"fiscal_year": 2025, "period_end": "2025-09-28"}, "prior": {"fiscal_year": 2024, "period_end": "2024-09-29"}}
OVER = "Net revenues increased $1.0 billion, or 3%, over fiscal 2024, primarily due to net new company-operated store growth."        # about 2025
PRIOR = "Net revenues increased $0.8 billion in 2024, primarily due to higher volume."                                                # about 2024
EARLIER = "Net revenues increased $0.8 billion in 2024 compared to 2023, primarily due to higher volume."                             # about 2024, and says so
UNSEEN = "Net revenues, 2025 v. fiscal 2024, increased due to higher volume."                                                         # names 2025 in a form the pattern misses
QUOTES = [OVER, PRIOR, EARLIER, UNSEEN]


@pytest.fixture
def run(harness, monkeypatch):  # noqa: F811
    build, calls = harness
    original = app.run_question

    def go(quote, answer, fiscal_metadata=YEARS):
        calls.clear()
        monkeypatch.setattr(app, "run_question", lambda *a: original(*a[:6], SimpleNamespace(fiscal_metadata=fiscal_metadata), a[7]))
        rec, ctx = build("Q_REV_001", REV, [doc("p0", quote)], mini((1, quote, "direct")), answer)
        return rec, ctx, list(calls)
    return go


@pytest.mark.parametrize("quote", QUOTES)
def test_off_keeps_the_current_rule_and_the_current_input(run, monkeypatch, quote):
    monkeypatch.delenv(app.SECOND_REVIEW, raising=False)
    rec, ctx, calls = run(quote, None)
    assert calls == [app.MINI] and rec["prior_period_excluded_evidence"] == ["p0"] and ctx.causes == {}


@pytest.mark.parametrize("quote", [OVER, UNSEEN])
def test_a_sentence_about_the_target_year_reaches_the_second_review_and_can_be_used(run, on, quote):  # noqa: F811
    rec, ctx, calls = run(quote, sol_output(1, quote, support="direct"))
    assert calls == [app.MINI, app.SOL] and rec["second_review"]["passages"] == ["p0"]
    assert rec["sol_input"]["comparison_period"] == TOLD and set(rec["sol_input"]) == {"requirement", "passages", "mini", "comparison_period"}
    assert roles(rec) == {"p0": "direct"} and list(ctx.causes) == ["p0"] and "prior_period_excluded_evidence" not in rec


def test_a_sentence_the_second_review_places_in_the_prior_year_is_not_used(run, on):  # noqa: F811
    answer = sol_output(1, PRIOR, support="direct")
    answer["claims"][0]["period_matches"] = False
    rec, ctx, calls = run(PRIOR, answer)
    assert calls == [app.MINI, app.SOL] and ctx.causes == {} and not any(roles(rec).values())


def test_an_explicit_conflict_is_excluded_whatever_the_second_review_says(run, on):  # noqa: F811
    rec, ctx, calls = run(EARLIER, sol_output(1, EARLIER, support="direct"))
    assert calls == [app.MINI] and rec["prior_period_excluded_evidence"] == ["p0"] and ctx.causes == {}      # no call is spent on it
    other = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=YEARS), rec={"sol_input": {"comparison_period": TOLD}})
    assert app.excluded_for_year({"quote": EARLIER, "period_matches": True}, other)


@pytest.mark.parametrize("name", ["target", "prior"])
def test_years_that_are_not_verified_are_not_stated(run, on, name):  # noqa: F811
    unverified = copy.deepcopy(YEARS)
    unverified[name]["status"] = "unverified"
    rec, _, calls = run(OVER, sol_output(1, OVER), unverified)
    assert calls == [app.MINI, app.SOL] and "comparison_period" not in rec["sol_input"]


@pytest.mark.parametrize(("sol_input", "link", "excluded"), [
    ({"comparison_period": TOLD}, {"period_matches": True}, False),
    ({"comparison_period": TOLD}, {"period_matches": False}, True),
    ({"comparison_period": TOLD}, {}, True),                                  # a claim of the first review does not say which year
    ({}, {"period_matches": True}, True),                                     # an answer given without knowing the years
    (None, {"period_matches": True}, True),
])
def test_only_an_answer_given_with_the_years_lifts_the_rule(sol_input, link, excluded):
    ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=YEARS), rec={} if sol_input is None else {"sol_input": sol_input})
    assert app.excluded_for_year({"quote": OVER, **link}, ctx) is excluded


@pytest.mark.parametrize("switch", ["on", "off"])
@pytest.mark.parametrize("told", [True, False])
def test_a_saved_answer_is_judged_by_what_it_was_told(monkeypatch, switch, told):
    monkeypatch.setenv(app.SECOND_REVIEW, switch)
    passage = doc("p0", OVER)
    filing = recheck._Filing.__new__(recheck._Filing)
    filing.engine, filing.docs, filing.by_id, filing.definitions = app, [passage], {"p0": passage}, {}
    record = {"candidates": [passage], "fiscal_metadata": YEARS, "mini": {"parsed": mini((1, OVER, "direct"))}, "sol": {"parsed": sol_output(1, OVER, support="direct")},
              "sol_input": {"comparison_period": TOLD} if told else {}}
    got = filing.decide({"question_id": "Q_REV_001", "question": "How did management explain the change in revenue during the period?"}, record)
    assert [(x["role"], x["reason"]) for x in got["p0"]] == ([("direct", got["p0"][0]["reason"])] if told else [(None, "earlier_year_only")])


# ---- retrieval configuration F
HEADING = "FISCAL 2025 COMPARED TO FISCAL 2024"


def retrieve(monkeypatch, docs):
    """The passages rank in document order: each one is a little further from the query than the one before."""
    asked = []
    vectors = np.zeros((len(docs), len(docs) + 1))
    for i in range(len(docs)):
        vectors[i, 0], vectors[i, i + 1] = 1, i / 10
    monkeypatch.setattr(app, "embed", lambda client, texts, record: asked.extend(texts) or np.eye(1, len(docs) + 1))
    ctx = SimpleNamespace(args=SimpleNamespace(fiscal_metadata=YEARS, current="2025-09-28", prior="2024-09-29"), question={"question": "Why?"}, docs=docs, vectors=vectors, client=None, rows=[], rec={})
    app.question_retrieval(ctx)
    return asked[0], [c["id"] for c in ctx.candidates], ctx.rec


def passages():
    path = [*MDA, HEADING]
    docs = [doc(f"p{i}", f"Net revenues explanation number {i} with enough words.", path) for i in range(20)]
    docs[3]["text"] = "Fiscal 2025 compared to fiscal 2024:"                   # the heading of its own section, other case and punctuation
    docs[5]["text"] = "Item 7. MD&A"                                           # a heading higher up is not this section's heading
    docs[17]["text"] = HEADING                                                 # ranked after the last one kept
    for d in docs:
        d.update(ticker="T", accession="a", filing_date="2025-11-14")
    return docs


@pytest.mark.parametrize("value", [None, "off", "true", "F"])
def test_retrieval_is_unchanged_unless_switched_on(monkeypatch, value):
    monkeypatch.delenv(app.RETRIEVAL_F, raising=False) if value is None else monkeypatch.setenv(app.RETRIEVAL_F, value)
    query, ids, rec = retrieve(monkeypatch, passages())
    assert query == "Why? FY2025 FY2024 periods ending 2025-09-28 and 2024-09-29" and ids == [f"p{i}" for i in range(15)] and "retrieval_f" not in rec


def test_retrieval_f_asks_for_the_target_year_and_gives_the_place_of_a_heading_to_the_next_passage(monkeypatch):
    monkeypatch.setenv(app.RETRIEVAL_F, "on")
    query, ids, rec = retrieve(monkeypatch, passages())
    assert query == "Why? FY2025" == rec["retrieval_query"] and ids == [f"p{i}" for i in range(16) if i != 3] and rec["retrieval_f"] == {"headings_left_out": ["p3"]}


def test_retrieval_f_with_fewer_passages_than_places(monkeypatch):
    monkeypatch.setenv(app.RETRIEVAL_F, "on")
    _, ids, rec = retrieve(monkeypatch, passages()[:5])
    assert ids == ["p0", "p1", "p2", "p4"] and rec["retrieval_f"] == {"headings_left_out": ["p3"]}
