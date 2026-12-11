"""V1.0.1 public demo access model: per-session review sandboxes, password-unlocked sessions
(server side, PBKDF2, expiry, rate limiting), Live Analysis gating, monthly cap, SQLite journal
mode. No API key, no network; the Live engine is the mock."""

import sqlite3
import time
from contextlib import closing

import pytest
from s3_ui import access, identity, run_store
from s3_ui import live_runner as lr
from s3_ui import review as rv
from streamlit.testing.v1 import AppTest

PASSWORD = "correct horse battery staple"
HASH = access.make_hash(PASSWORD, iterations=1_000)  # low iteration count: test speed only
RUN = "MSFT-382dd147"


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("S3_REVIEW_WRITES", "session")
    monkeypatch.setenv("S3_ACCESS_PBKDF2", HASH)
    return monkeypatch


def _service(state: dict, name: str) -> rv.ReviewService:
    root = access.review_root(state)
    return rv.ReviewService(
        run_store.load_demo(RUN),
        rv.ReviewStore(root / "reviews.sqlite"),
        runtime="382dd147",
        identity=identity.SelfEnteredIdentity().current(name, {}),
        root=root,
    )


# password material and rate limiting


def test_password_hash_round_trip_and_malformed_values():
    assert access.check_password(PASSWORD, HASH)
    assert not access.check_password("wrong", HASH)
    assert PASSWORD not in HASH
    for bad in ("", "x", "sha1$1$a$b", "pbkdf2_sha256$x$y$z"):
        assert not access.check_password(PASSWORD, bad)
    assert access.make_hash(PASSWORD) != access.make_hash(PASSWORD)  # salted


def test_limiter_per_ip_and_total():
    lim = access.Limiter(per_ip=5, total=30)
    for _ in range(5):
        lim.fail("1.1.1.1", t=0)
    assert lim.blocked("1.1.1.1", t=1) and not lim.blocked("2.2.2.2", t=1)
    assert not lim.blocked("1.1.1.1", t=access.WINDOW_S + 1)  # window expired
    lim = access.Limiter(per_ip=5, total=30)
    for i in range(30):
        lim.fail(f"10.0.0.{i}", t=0)
    assert lim.blocked("9.9.9.9", t=1)


def test_client_ip_is_the_last_forwarded_entry():
    assert access.client_ip({"X-Forwarded-For": "6.6.6.6, 38.0.0.1"}) == "38.0.0.1"
    assert access.client_ip({}) == "unknown"


# unlock, expiry, lock


def test_unlock_requires_configuration_and_the_right_password(monkeypatch):
    state: dict = {}
    lim = access.Limiter()
    assert "No access password" in access.unlock(state, PASSWORD, "ip", lim)
    monkeypatch.setenv("S3_ACCESS_PBKDF2", HASH)
    assert "not correct" in access.unlock(state, "wrong", "ip", lim)
    assert not access.is_unlocked(state)
    assert access.unlock(state, PASSWORD, "ip", lim) == ""
    assert access.is_unlocked(state)
    assert PASSWORD not in repr(state)  # only an expiry time is kept
    access.lock(state)
    assert not access.is_unlocked(state)


def test_unlock_expires_and_lockout_blocks_even_the_right_password(monkeypatch):
    monkeypatch.setenv("S3_ACCESS_PBKDF2", HASH)
    state = {access.UNLOCKED_UNTIL: time.time() - 1}
    assert not access.is_unlocked(state)
    lim = access.Limiter()
    for _ in range(access.PER_IP_FAILURES):
        access.unlock(state, "wrong", "ip", lim)
    assert "Too many failed attempts" in access.unlock(state, PASSWORD, "ip", lim)
    assert access.unlock(state, PASSWORD, "other-ip", lim) == ""


# where review records go


def test_local_default_keeps_v1_behaviour():
    assert access.review_root({}) == rv.var_dir()


def test_visitor_sessions_are_private_sandboxes_outside_var(public):
    a, b = {}, {}
    root_a, root_b = access.review_root(a), access.review_root(b)
    assert root_a != root_b
    assert rv.var_dir() not in root_a.parents
    svc_a = _service(a, "Same Name")
    svc_b = _service(b, "Same Name")
    svc_a.save_decision("Q_INV_001", "further_investigation", "Visitor A.", "Same Name", True)
    assert svc_a.decisions() and not svc_b.decisions()  # same name, different sessions
    assert not (rv.var_dir() / "reviews.sqlite").exists()
    assert not (rv.var_dir() / "audit").exists()
    assert (root_a / "audit").is_dir()
    assert "not saved" in access.workspace_label(a)


def test_unlocked_session_writes_uat_records_apart_from_verified_data(public):
    state: dict = {}
    assert access.unlock(state, PASSWORD, "ip", access.Limiter()) == ""
    assert access.review_root(state) == rv.var_dir() / "uat"
    _service(state, "Tester").save_decision("Q_INV_001", "approve", "", "Tester", True)
    assert (rv.var_dir() / "uat" / "reviews.sqlite").is_file()
    assert not (rv.var_dir() / "reviews.sqlite").exists()
    assert "UAT" in access.workspace_label(state)


# Live Analysis gating and limits


def _cfg(**kw):
    base = dict(enabled=True, engine="mock", timeout_s=60, daily_usd=1.00, monthly_usd=5.00)
    base.update(kw)
    return lr.LiveConfig(**base)


def test_live_refused_on_the_server_without_an_unlocked_session(public):
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    req = lr.Request("ORCL")
    assert any("Unlock" in p for p in runner.preflight(req, None, "self:a", True))
    assert any("Unlock" in p for p in runner.preflight(req, PASSWORD, "self:a", True))
    # V1.0.2: an unlocked session also needs a PIN-verified profile (tests/app/test_profiles.py)
    assert runner.preflight(req, None, "profile:p", True, unlocked=True, profile_id="p") == []
    with pytest.raises(lr.LiveError):
        runner.start(req, None, "self:a", "A", True)  # a direct call is refused as well
    off = lr.LiveRunner(_cfg(enabled=False), runtime="382dd147")
    assert any("turned off" in p for p in off.preflight(req, None, "self:a", True, unlocked=True))


def test_monthly_cap(public):
    runner = lr.LiveRunner(_cfg(monthly_usd=0.10, per_run_usd=0.20), runtime="382dd147")
    problems = runner.preflight(lr.Request("ORCL"), None, "self:a", True, unlocked=True)
    assert any("Monthly Live budget" in p for p in problems)
    book = lr.BudgetBook(rv.var_dir() / "budget-test.sqlite")
    book.reserve("r1", "u", 3, daily=100, monthly=5)
    with pytest.raises(lr.LiveError, match="Monthly"):
        book.reserve("r2", "u", 3, daily=100, monthly=5)


def test_monthly_cap_default_from_environment(monkeypatch):
    assert lr.LiveConfig.from_env().monthly_usd == 5.00
    monkeypatch.setenv("S3_LIVE_MONTHLY_USD", "2.5")
    assert lr.LiveConfig.from_env().monthly_usd == 2.5


# storage


@pytest.mark.parametrize(("value", "expected"), [("DELETE", "delete"), (None, "wal")])
def test_sqlite_journal_mode(monkeypatch, tmp_path, value, expected):
    if value:
        monkeypatch.setenv("S3_SQLITE_JOURNAL", value)
    store = rv.ReviewStore(tmp_path / "j" / "reviews.sqlite")
    with closing(sqlite3.connect(store.path)) as db:
        assert db.execute("PRAGMA journal_mode").fetchone()[0] == expected


# the app in public mode


def test_public_mode_main_script_shows_the_password_field_and_no_secret(public):
    at = AppTest.from_file(str(run_store.APP / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Access password" in t.label for t in at.sidebar.text_input)
    rendered = " ".join(str(e.value) for e in [*at.markdown, *at.caption, *at.sidebar.caption])
    assert PASSWORD not in rendered and HASH not in rendered


def _panel():
    import streamlit as st
    from s3_ui import access, shell

    with st.sidebar:
        shell.access_panel()
    st.caption(access.workspace_label(st.session_state))


def test_unlock_flow_in_the_sidebar_clears_the_typed_password(public):
    at = AppTest.from_function(_panel, default_timeout=30).run()
    assert "not saved" in at.caption[0].value
    at.sidebar.text_input(key="access_pw").input("wrong")
    at.sidebar.button(key="access_unlock").click().run()
    assert "not correct" in " ".join(c.value for c in at.sidebar.caption)
    at.sidebar.text_input(key="access_pw").input(PASSWORD)
    at.sidebar.button(key="access_unlock").click().run()
    assert at.session_state.access_pw == ""
    assert "UAT" in at.caption[0].value
    at.sidebar.button(key="access_lock").click().run()
    assert "not saved" in at.caption[0].value
