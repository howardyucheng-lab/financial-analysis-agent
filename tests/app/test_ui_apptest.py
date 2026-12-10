"""AC3 in Streamlit: every Cached Demo company and question renders with the network blocked.

The page shows the saved claims, figures and links. Uses Streamlit AppTest; no API key, no browser.
"""

import html
import socket

import pytest

pytest.importorskip("streamlit")
from s3_ui import presentation as p  # noqa: E402
from s3_ui import run_store  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

TICKERS = ["MDLZ", "UNP", "ORCL", "SHW", "VZ"]


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


def _page(page: str):
    import sys
    from pathlib import Path

    import streamlit as st

    sys.path.insert(0, str(Path.cwd() / "app"))
    from s3_ui import shell
    from s3_ui.pages import investigation, overview

    shell.inject_css()
    ctx = shell.context()
    shell.header(ctx)
    (overview.render if page == "overview" else investigation.render)(ctx)
    st.session_state["_rendered"] = True


def _run(page, ticker, question=None):
    at = AppTest.from_function(_page, args=(page,), default_timeout=60)
    at.session_state["mode"] = "Cached Demo"
    at.session_state["ticker"] = ticker
    if question:
        at.session_state["question"] = question
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at, " ".join(m.value for m in at.markdown)


def test_main_script_runs():
    at = AppTest.from_file(str(run_store.APP / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown)
    assert html.escape(p.DISCLAIMER) in text


@pytest.mark.parametrize("ticker", TICKERS)
def test_overview_renders(ticker):
    run = run_store.load_demo(ticker)
    _at, text = _run("overview", ticker)
    assert html.escape(run.company) in text
    assert run.filing["accession"] in text
    for name in run.signal_order:
        assert html.escape(p.signal_label(name)) in text
    entry = run_store.demo_entry(ticker)
    if entry["role"] == "held_out":
        assert "Held-out" in text and "bb9bd377" in text


@pytest.mark.parametrize("ticker", TICKERS)
def test_every_question_shows_saved_content(ticker):
    run = run_store.load_demo(ticker)
    for q in run.questions:
        _at, text = _run("investigation", ticker, q["question_id"])
        assert html.escape(q["question"]) in text
        for f in q["verified_findings"]:
            assert p.engine_value(f["value"], f["unit"])[0] in text
        for e in q["authorized_explanations"]:
            assert html.escape(e["claim"]["claim"]) in text
            for s in e["sources"]:
                assert html.escape(run.link_for(s["id"])) in text
        candidates = p.split_cards(q)["candidates"]
        if candidates:
            assert "NOT AUTHORIZED" in text
            for card in candidates:
                assert html.escape(run.link_for(card["id"])) in text
        if p.answer_mode(q) == "refusal":
            assert p.REFUSAL_TEXT in text
        for sid in q["signal_ids"]:
            assert html.escape(p.result_text(run.signals[sid])) in text


def test_multi_signal_question_lists_every_signal(tmp_path, monkeypatch):
    """No V1 demo question has two signals: a copy of MDLZ gets a second signal on one question."""
    import json
    import shutil

    demo = tmp_path / "demo"
    shutil.copytree(run_store.DEMO_DIR / "MDLZ", demo / "MDLZ")
    shutil.copyfile(run_store.DEMO_DIR / "catalog.json", demo / "catalog.json")
    path = demo / "MDLZ/composer/investigation-report.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    report["questions"][0]["signal_ids"] = ["operating_margin_deterioration", "low_current_ratio"]
    path.write_text(json.dumps(report), encoding="utf-8")
    monkeypatch.setattr(run_store, "DEMO_DIR", demo)
    run = run_store.load_demo("MDLZ")
    qid = run.questions[0]["question_id"]
    _at, text = _run("investigation", "MDLZ", qid)
    assert "Triggering signals (2)" in text
    for sid in ("operating_margin_deterioration", "low_current_ratio"):
        assert html.escape(p.signal_label(sid)) in text
        assert html.escape(p.rule_text(run.signals[sid])) in text
