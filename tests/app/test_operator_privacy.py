"""Live history is public, but the operator who started a run is not: the name stays in
status.json and the audit trail (administrative inspection with Azure access) and never reaches
the browser (pages, run URLs, run lists, captions). Mock engine; no API key, no network."""

import json

import pytest
from s3_ui import access, run_store
from s3_ui import live_runner as lr
from streamlit.testing.v1 import AppTest

PASSWORD = "correct horse battery staple"
HASH = access.make_hash(PASSWORD, iterations=1_000)  # low iteration count: test speed only
NAME = "Zelda Operatorname"


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("S3_REVIEW_WRITES", "session")
    monkeypatch.setenv("S3_ACCESS_PBKDF2", HASH)
    monkeypatch.setenv("S3_LIVE_ENABLED", "1")
    monkeypatch.setenv("S3_LIVE_ENGINE", "mock")
    monkeypatch.setenv("S3_MOCK_DELAY", "0.01")
    monkeypatch.setenv("S3_MOCK_SCENARIO", "success")
    return monkeypatch


def _mock_run() -> str:
    runner = lr.LiveRunner(lr.LiveConfig.from_env(), runtime="382dd147")
    run_id = runner.start(lr.Request("ORCL"), None, f"self:{NAME.casefold()}", NAME, True, True)
    runner._threads[run_id].join(timeout=120)
    return run_id


def _page(page):
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path.cwd() / "app"))
    from s3_ui import shell
    from s3_ui.pages import investigation, overview, reports, review

    ctx = shell.context()
    shell.header(ctx)  # includes the Live run selector
    pages = {"overview": overview, "investigation": investigation, "review": review}
    pages["reports"] = reports
    pages[page].render(ctx)


def _rendered(at) -> str:
    parts = []
    for kind in ("markdown", "caption", "text", "info", "warning", "error", "success", "code"):
        parts += [str(e.value) for e in getattr(at, kind)]
    for box in at.selectbox:
        parts += [str(box.format_func(o)) if box.format_func else str(o) for o in box.options]
    return " ".join(parts)


def test_backend_keeps_the_operator_and_public_views_drop_it(public):
    run_id = _mock_run()
    runner = lr.LiveRunner(lr.LiveConfig.from_env(), runtime="382dd147")
    on_disk = json.loads((runner.folder(run_id) / "status.json").read_text(encoding="utf-8"))
    assert on_disk["operator"] == NAME and NAME.casefold() in on_disk["user_id"]
    actors = [e["actor"] for e in runner.audit.events()]
    assert NAME in actors  # administrative inspection: status.json and the audit trail
    for view in (runner.public_status(run_id), *runner.public_runs()):
        assert "operator" not in view and "user_id" not in view
        assert NAME.casefold() not in json.dumps(view).casefold()
    assert runner.public_active() is None
    assert NAME not in lr.live_entry(runner.public_status(run_id))["note"]
    assert NAME not in json.dumps(lr.live_entry(runner.status(run_id)))  # even from raw status


@pytest.mark.parametrize("page", ["overview", "investigation", "review", "reports"])
def test_visitor_sees_the_live_run_but_not_its_operator(public, page):
    run_id = _mock_run()
    at = AppTest.from_function(_page, args=(page,), default_timeout=90)
    at.query_params["mode"] = "live"
    at.query_params["live"] = run_id  # a direct run URL, as a visitor (not unlocked)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    text = _rendered(at)
    assert run_id in text or "ORCL" in text  # the historical result is visible to visitors
    assert NAME.casefold() not in text.casefold()
    assert "self:" not in text


def test_visitor_main_script_live_list_has_no_operator(public):
    _mock_run()
    at = AppTest.from_file(str(run_store.APP / "streamlit_app.py"), default_timeout=90)
    at.query_params["mode"] = "live"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert NAME.casefold() not in _rendered(at).casefold()
