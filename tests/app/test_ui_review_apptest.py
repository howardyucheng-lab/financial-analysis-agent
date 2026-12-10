"""M2 in Streamlit: Review Center forms, gate, supersession, Investigation status, Reports page.

Uses AppTest with the network blocked; reviews are stored in a temporary folder (conftest).
"""

import socket

import pytest

pytest.importorskip("streamlit")
from s3_ui import review as rv  # noqa: E402
from s3_ui import run_store  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

FAKE_KEY = "sk-FAKEtestKEY0123456789abcdefABCDEF"


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def _page(page: str, header: bool = True):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path.cwd() / "app"))
    from s3_ui import shell
    from s3_ui.pages import investigation, overview, reports, review

    shell.inject_css()
    ctx = shell.context()
    if header:  # AppTest cannot re-serialize the single-select segmented control on a rerun
        shell.header(ctx)
    {
        "overview": overview.render,
        "investigation": investigation.render,
        "review": review.render,
        "reports": reports.render,
    }[page](ctx)


def _app(page, run_id, header=True, **state):
    at = AppTest.from_function(_page, args=(page, header), default_timeout=60)
    at.session_state["mode"] = "Cached Demo"
    at.session_state["run"] = run_id
    for k, v in state.items():
        at.session_state[k] = v
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _text(at) -> str:
    return " ".join(m.value for m in at.markdown)


def _key(run_id, *parts):
    return "rv:" + ":".join((run_id, *parts))


def _submit(at, label):
    button = next(b for b in at.button if b.label.startswith(label))
    button.click().run()
    assert not at.exception, [e.value for e in at.exception]


def test_review_flow_in_the_page():
    run_id = "ORCL-1c7a5f6b"
    at = _app("review", run_id, False, reviewer="Analyst A", focus_q="Q_CA_001")
    assert "Review queue" in _text(at) and "Report Approval Gate" in _text(at)
    assert "No report decision is available yet" in _text(at)

    # validation: Reject without notes is refused, the choice stays, nothing is stored
    k = _key(run_id, "Q_CA_001", "decision")
    at.radio(key=k + ":choice").set_value("reject")
    _submit(at, "Save decision")
    assert "Notes are required for Reject." in _text(at)
    assert at.radio(key=k + ":choice").value == "reject"
    assert rv.ReviewStore().decision_history(run_id) == []

    for qid in ("Q_CA_001", "Q_CL_001"):
        at.session_state["focus_q"] = qid
        at.run()
        k = _key(run_id, qid, "decision")
        at.radio(key=k + ":choice").set_value("approve")
        _submit(at, "Save decision")
        assert f"{qid}: Approve saved." in " ".join(t.value for t in at.toast)

    k = _key(run_id, "report")
    at.radio(key=k + ":choice").set_value("approve")
    _submit(at, "Submit report decision")
    assert "Confirm the approval statement." in _text(at)
    at.checkbox(key=k + ":statement").check()
    _submit(at, "Submit report decision")
    assert "Approved" in _text(at)

    # change a question decision: the report decision is superseded and kept in history
    at.session_state["focus_q"] = "Q_CL_001"
    at.run()
    k = _key(run_id, "Q_CL_001", "decision")
    at.radio(key=k + ":choice").set_value("further_investigation")
    at.text_area(key=k + ":note").input("Check the lease liabilities.")
    _submit(at, "Save new decision")
    text = _text(at)
    assert "was superseded by this change" in text and "Superseded report decisions" not in text
    assert any(e.label.startswith("Superseded report decisions (1)") for e in at.expander)
    events = [e["event"] for e in rv.AuditLog(run_id, rv.var_dir() / "audit").events()]
    assert events.count("report.decision_superseded") == 1
    assert "Hash chain verified" in _text(at)


def test_candidate_acknowledgement_is_required_in_the_page():
    run_id = "UNP-1c7a5f6b"
    at = _app("review", run_id, False, reviewer="Analyst A", focus_q="Q_NET_001")
    assert "Why the candidates were not authorized" in _text(at)
    k = _key(run_id, "Q_NET_001", "decision")
    at.radio(key=k + ":choice").set_value("approve")
    _submit(at, "Save decision")
    assert "candidate evidence was not authorized" in _text(at)
    at.checkbox(key=k + ":ack").check()
    _submit(at, "Save decision")
    assert rv.ReviewStore().current_decisions(run_id)["Q_NET_001"]["candidates_acknowledged"]


def test_sensitive_note_is_refused_in_the_page():
    run_id = "UNP-1c7a5f6b"
    at = _app("review", run_id, False, reviewer="Analyst A", focus_q="Q_OCF_001")
    k = _key(run_id, "Q_OCF_001", "note")
    at.radio(key=k + ":category").set_value("disagree")
    at.text_area(key=k + ":text").input(f"key {FAKE_KEY}")
    _submit(at, "Add note")
    assert "credential, e-mail address or local file path" in _text(at)
    assert rv.ReviewStore().notes(run_id) == []
    assert FAKE_KEY not in _text(at)


def test_investigation_and_overview_show_the_human_decision():
    run_id = "VZ-bb9bd377"
    svc = rv.ReviewService(run_store.load_demo(run_id), runtime="382dd147")
    svc.save_decision("Q_NET_001", "reject", "Accounting basis mismatch (BC-61).", "Analyst A")
    at = _app("investigation", run_id, question="Q_NET_001")
    text = _text(at)
    assert "Accounting basis mismatch (BC-61)." in text
    assert "Review this question" in [b.label for b in at.button]
    assert "Q_NET_001 · AI: Answered · Review: Reject" in str(at.radio(key="question").proto)
    at = _app("overview", run_id)
    assert "1/4 questions decided" in _text(at) and "In review" in _text(at)


def test_reports_page_downloads_and_history():
    run_id = "SHW-bb9bd377"
    at = _app("reports", run_id)
    text = _text(at)
    assert "UNREVIEWED" in text and "Analysis history" in text
    for other in run_store.load_catalog():
        assert other["run_id"] in text
    labels = [b.label for b in at.button]
    assert "Review package (zip)" in labels  # disabled button until a report decision
    svc = rv.ReviewService(run_store.load_demo(run_id), runtime="382dd147")
    for q in svc.run.questions:
        svc.save_decision(q["question_id"], "approve", "", "Analyst A")
    svc.decide_report("approve", "Analyst A", "", True)
    at = _app("reports", run_id)
    assert "Approved" in _text(at) and "UNREVIEWED — no human" not in _text(at)
