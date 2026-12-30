"""What a visitor types or sends must not break the page, reach the permanent log or show code.
No API key, no network."""

import json
import tomllib

import pytest
from s3_ui import access, run_store, shell
from s3_ui import live_runner as lr
from streamlit.testing.v1 import AppTest


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("S3_REVIEW_WRITES", "session")
    monkeypatch.setenv("S3_ACCESS_PBKDF2", access.make_hash("not used here", iterations=1_000))
    monkeypatch.setenv("S3_LIVE_ENABLED", "1")
    monkeypatch.setenv("S3_LIVE_ENGINE", "mock")


def _open(name):
    at = AppTest.from_file(str(run_store.APP / "streamlit_app.py"), default_timeout=60)
    at.session_state["reviewer"] = name
    return at.run()


REFUSED = ["visitor@example.com", "x" * 81, "sk-" + "a" * 24]


@pytest.mark.parametrize("name", REFUSED)
def test_a_name_that_may_not_be_stored_gets_a_hint_and_not_an_error_page(public, name):
    at = _open(name)
    assert not at.exception, [e.message for e in at.exception]
    side = " ".join(m.value for m in at.sidebar.markdown)
    assert shell.NAME_REFUSED in side and 'role="alert"' in side
    assert name not in side
    assert "Enter a reviewer name" in " ".join(m.value for m in at.main.markdown)
    assert access.SANDBOX_ID not in at.session_state  # no workspace, so nothing was written


@pytest.mark.parametrize("name", ["", "Visitor", "Yu-Hao C."])
def test_no_hint_for_a_usual_name_or_none(public, name):
    at = _open(name)
    assert not at.exception
    assert shell.NAME_REFUSED not in " ".join(m.value for m in at.sidebar.markdown)
    assert (access.SANDBOX_ID in at.session_state) == bool(name)


@pytest.mark.parametrize("ticker", ["A@B.CO", "X" * 5_000])
def test_a_refused_run_request_does_not_store_what_was_typed(public, ticker):
    runner = lr.LiveRunner(lr.LiveConfig.from_env(), runtime="382dd147")
    with pytest.raises(lr.LiveError) as refused:
        runner.start(lr.Request(ticker), None, "self:visitor", "Visitor", True, unlocked=False)
    assert any("access password" in x for x in refused.value.problems)
    (line,) = runner.audit.path.read_text(encoding="utf-8").splitlines()
    assert json.loads(line)["details"]["ticker"] == "(not valid)" and len(line) < 1_000
    assert not runner.runs()


def test_the_site_hides_error_details_and_limits_uploads():
    text = (run_store.APP.parent / ".streamlit/config.toml").read_text(encoding="utf-8")
    config = tomllib.loads(text)
    assert config["client"]["showErrorDetails"] == "none"
    assert config["server"]["maxUploadSize"] == 1
