"""Direct Answer: every question answers from saved results, consistently with the engine's own
requirements, authorization results, gaps and status (presentation only; no engine change)."""

import copy
from pathlib import Path

import pytest
from s3_ui import answer as ans
from s3_ui import run_store
from s3_ui.decision_trace import load_record

DEMO = Path(run_store.DEMO_DIR)
ROOT = Path(__file__).resolve().parents[2]
LIVE = ROOT / "docs/S3-simplified-mvp/experiments/m4-live-orcl/var/runs"
RAG_WORDS = ("retrieved filing passage", "No retrieved", "evidence retrieved so far")


def _runs():
    runs = [run_store.load_demo(e["run_id"]) for e in run_store.load_catalog()]
    runs += [run_store.load_run(p / "output") for p in sorted(LIVE.glob("live-*"))
             if (p / "output/composer/investigation-report.json").is_file()]  # fmt: skip
    return runs


def _all():
    return [(run, q) for run in _runs() for q in run.questions]


def _answer(run, q):
    return ans.build(q, run.fiscal, run.company, load_record(run.folder, q["question_id"]))


def _text(a):
    return " ".join(a.lead + a.notes + [a.explanation_note] + [m.text for m in a.missing])


def _not_supported(q):
    return {
        r["requirement_id"]
        for r in q["requirements"]
        if (r.get("llm_evaluation") or {}).get("status") != "supported"
    }


def test_every_saved_question_gets_a_direct_answer_with_the_engine_status():
    pairs = _all()
    assert len(pairs) >= 25
    for run, q in pairs:
        a = _answer(run, q)
        assert a.lead and a.lead[0], q["question_id"]
        assert a.status == q["display_status"]  # never changed by the presentation


def test_missing_information_matches_the_unsupported_requirements():
    for run, q in _all():
        a = _answer(run, q)
        shown = {m.requirement for m in a.missing}
        assert shown == _not_supported(q), (run.ticker, q["question_id"])
        if q["display_status"] == "Answered":
            assert not a.missing


def test_objective_questions_use_financial_verification_reasons_not_rag_messages():
    seen = 0
    for run, q in _all():
        if q["question_id"] not in ans.OBJECTIVE:
            continue
        seen += 1
        a = _answer(run, q)
        assert not any(w in _text(a) for w in RAG_WORDS), (run.ticker, q["question_id"], _text(a))
        note = ans.status_note(q, "default")
        assert note == "default" if q["display_status"] == "Answered" else "Financial" in note
    assert seen >= 15


def test_figures_are_the_engine_values_unchanged():
    for run, q in _all():
        a = _answer(run, q)
        if a.kind == "composition":
            engine = [(f["label"], f["value"]) for f in q["verified_findings"]]
            shown = [(f.label, f.value) for f in a.rows + ([a.total] if a.total else [])]
            assert sorted(shown) == sorted(engine)
        if a.kind == "reconciliation":
            # no rows were saved when the statement could not be read (NVDA V1.2): none are shown
            rows = q["structured_reconciliation"]["reconciliation"].get("rows") or []
            assert [(f.label, f.value) for f in a.rows] == [(r["label"], r["value"]) for r in rows]


def test_vz_current_assets_separates_verified_rows_from_unverified_and_unconfirmed_checks():
    run = run_store.load_demo("VZ-1c7a5f6b")
    q = run.question("Q_CA_001")
    a = _answer(run, q)
    assert q["display_status"] == "Insufficient Evidence"  # the engine result, kept
    assert a.lead[0].startswith("Not confirmed.")
    assert len(a.rows) == 4 and a.total.label == "Total current assets"
    assert all("Company Facts matched to original rendered iXBRL cell" in f.verification
               for f in a.rows + [a.total])  # fmt: skip
    assert "S3 did not compute it" in " ".join(a.notes)
    assert [u.split(" (")[0] for u in a.unverified] == [
        "Accounts receivable", "Less Allowance for credit losses", "One unlabeled row"]  # fmt: skip
    r1, r2 = a.missing
    assert r1.requirement == "R1" and "3 row(s)" in r1.text
    assert r2.requirement == "R2" and "only when every row" in r2.text
    assert r2.recorded.startswith(ans.GENERIC_INSUFFICIENT)  # the recorded text is kept for audit


def test_mdlz_partial_answer_states_what_remains_unexplained():
    run = run_store.load_demo("MDLZ-da2f8ed9")
    q = run.question("Q_OPI_001")
    a = _answer(run, q)
    assert a.explanations and q["display_status"] == "Partially Answered"
    (gap,) = a.missing
    assert gap.text.startswith("Explanation is partial")
    assert q["limitations_follow_up"]["open_questions"][0] in gap.text
    assert "No retrieved filing passage was authorized" not in gap.text


def test_change_answers_use_the_question_metric_only():
    run = run_store.load_demo("MDLZ-da2f8ed9")
    opm = _answer(run, run.question("Q_OPM_001")).lead[0]
    npm = _answer(run, run.question("Q_NPM_001")).lead[0]
    assert opm.startswith("Operating margin fell from 17.4%") and "−8.2 pp" in opm
    assert "revenue" not in opm.lower() and "+5.8%" not in opm
    assert npm.startswith("Net margin attributable to parent fell from 12.7%")


def test_rejected_candidates_cite_the_recorded_rejection_reason():
    run = run_store.load_demo("VZ-1c7a5f6b")
    a = _answer(run, run.question("Q_NET_001"))
    assert "different net income basis" in a.missing[0].text
    assert "not authorized" in a.missing[0].text


def _synthetic(qid, status="Insufficient Evidence", **extra):
    base = run_store.load_demo("MDLZ-da2f8ed9").question("Q_NET_001")
    q = copy.deepcopy(base)
    q.update(question_id=qid, display_status=status, **extra)
    return q


def test_disclosure_question_never_answers_no():
    q = _synthetic("Q_INV_002", authorized_explanations=[])
    assert _synthetic_answer(q).lead[0].startswith("Not confirmed.")
    assert "does not mean" in _synthetic_answer(q).lead[0]
    yes = _synthetic("Q_INV_002", "Answered", authorized_explanations=[{"claim": {"claim": "x"}}])
    assert _synthetic_answer(yes).lead[0].startswith("Yes")


def _synthetic_answer(q):
    run = run_store.load_demo("MDLZ-da2f8ed9")
    return ans.build(q, run.fiscal, run.company)


def test_unmapped_kinds_and_states_do_not_invent_figures():
    q = _synthetic("Q_DEBT_001", verified_findings=[])
    assert "did not record a single headline figure" in _synthetic_answer(q).lead[0]
    q = _synthetic("Q_INT_001", "Undetermined", requirements=[])
    q["limitations_follow_up"] = {"execution_error": "timeout", "information_gaps": []}
    a = _synthetic_answer(q)
    assert a.kind == "undetermined" and a.missing[0].text.endswith("timeout")
    rec = copy.deepcopy(run_store.load_demo("UNP-1c7a5f6b").question("Q_OCF_003"))
    rec["structured_reconciliation"]["reconciliation"]["residual_usd"] = "12000000"
    assert "USD 12 million" in " ".join(_synthetic_answer(rec).notes)


def _investigation(run_id, question):
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path.cwd() / "app"))
    import streamlit as st
    from s3_ui import shell
    from s3_ui.pages import investigation

    st.session_state.run = run_id
    st.session_state.question = question
    investigation.render(shell.context())


@pytest.mark.parametrize(
    ("run_id", "qid", "expected"),
    [
        ("VZ-1c7a5f6b", "Q_CA_001", ["Direct answer", "Rows the engine could not verify",
                                     "Financial verification incomplete", "Evidence assessment"]),
        ("ORCL-1c7a5f6b", "Q_CL_001", ["Direct answer", "USD 32,643 million",
                                       "Line items as reported"]),
        ("MDLZ-da2f8ed9", "Q_OPI_001", ["Direct answer", "Still unexplained", "Management"]),
    ],
)  # fmt: skip
def test_investigation_shows_direct_answer_first(run_id, qid, expected):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_function(_investigation, args=(run_id, qid), default_timeout=60)
    at.session_state["run"] = run_id
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown)
    for phrase in expected:
        assert phrase in text, phrase
    assert text.index("Direct answer") < text.index("Evidence assessment")
