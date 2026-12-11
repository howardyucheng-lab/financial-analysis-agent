"""V1.0.2 profile + 6-digit PIN access model: public visitor restrictions, profile creation and
duplicate names, PIN checks and persistent brute-force protection, cross-profile isolation of Live
runs and UAT reviews (server side), switching and expiry, persistence, the admin command line,
global budget and concurrency, no plaintext secrets. Mock engine only; no API key or network."""

import time

import pytest
from s3_ui import access, admin, profiles, run_store
from s3_ui import live_runner as lr
from s3_ui import review as rv
from streamlit.testing.v1 import AppTest

PASSWORD = "correct horse battery staple"
HASH = access.make_hash(PASSWORD, iterations=1_000)  # low iteration counts: test speed only
PIN_A, PIN_B = "482913", "750264"
RUN = "MSFT-382dd147"


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("S3_REVIEW_WRITES", "session")
    monkeypatch.setenv("S3_ACCESS_PBKDF2", HASH)
    monkeypatch.setenv("S3_MOCK_DELAY", "0.01")
    monkeypatch.setenv("S3_MOCK_SCENARIO", "success")
    return monkeypatch


def _store() -> profiles.ProfileStore:
    return profiles.ProfileStore(rv.var_dir() / "profiles.sqlite", iterations=1_000)


def _cfg(**kw):
    base = dict(enabled=True, engine="mock", timeout_s=60, daily_usd=1.00, monthly_usd=5.00)
    base.update(kw)
    return lr.LiveConfig(**base)


def _run(runner, profile_id, ticker="ORCL"):
    run_id = runner.start(
        lr.Request(ticker), None, profiles.PREFIX + profile_id, "P", True, True, profile_id
    )
    runner._threads[run_id].join(timeout=120)
    return run_id


def _unlocked() -> dict:
    state: dict = {}
    assert access.unlock(state, PASSWORD, "ip", access.Limiter()) == ""
    return state


# profiles and PINs


def test_create_profile_and_reject_duplicate_or_invalid_names(public):
    store = _store()
    pid = store.create("  Alice   Chen ", PIN_A, PIN_A)
    assert store.get(pid)["display_name"] == "Alice Chen"
    assert len(pid) == 36  # uuid4: stable and immutable
    for dup in ("alice chen", "ALICE CHEN", "  Alice Chen", "Ａlice Chen"):  # NFKC fullwidth
        with pytest.raises(profiles.ProfileError, match="already exists"):
            store.create(dup, PIN_B)
    for bad in ("", " ", "a", "x" * 41, "<script>", "Bob/Eve", "a\x00b"):
        with pytest.raises(profiles.ProfileError):
            store.create(bad, PIN_B)
    for pin in ("12345", "1234567", "abcdef", "12 456", "", None):
        with pytest.raises(profiles.ProfileError, match="6 digits"):
            store.create("Bob", pin)
    with pytest.raises(profiles.ProfileError, match="differ"):
        store.create("Bob", PIN_B, "000000")
    assert [n for _, n in store.names()] == ["Alice Chen"]


def test_pin_verification(public):
    store = _store()
    pid = store.create("Alice", PIN_A)
    assert store.verify(pid, PIN_A) == ""
    assert "not correct" in store.verify(pid, PIN_B)
    assert "not correct" in store.verify(pid, "abc")
    assert store.verify("no-such-id", PIN_A) == "Unknown profile."
    assert store.verify(pid, PIN_A) == "" and store.failures(pid, profiles.DAY_S) == 0
    assert PIN_A not in store.get(pid)["pin_hash"]


def test_pin_brute_force_lock_survives_restart_and_auto_deactivates(public):
    store = _store()
    pid = store.create("Alice", PIN_A)
    t0 = time.time()
    for i in range(profiles.LOCK_FAILURES):
        store.verify(pid, "000000", t=t0 + i)
    assert "Too many" in store.verify(pid, PIN_A, t=t0 + 10)  # even the right PIN
    restarted = _store()  # new process / container: failures are in profiles.sqlite
    assert "Too many" in restarted.verify(pid, PIN_A, t=t0 + 20)
    assert restarted.verify(pid, PIN_A, t=t0 + profiles.LOCK_WINDOW_S + 10) == ""
    events = [e["event"] for e in store.audit.events()]
    assert "profile.locked" in events and "profile.pin_refused" in events
    # 20 failures within 24 hours (spaced past each 15-minute lock) deactivate the profile
    t1 = t0 + 2 * profiles.LOCK_WINDOW_S
    for i in range(profiles.DAY_FAILURES):
        reason = store.verify(pid, "000000", t=t1 + (i // 5) * 1000 + i % 5)
    assert "deactivated" in reason
    assert not store.get(pid)["active"]
    assert "deactivated" in store.verify(pid, PIN_A, t=t1 + 90_000)
    assert pid not in dict(store.names())


# session: switching, logout, expiry


def test_profile_authorisation_ends_with_lock_expiry_switch_and_deactivation(public):
    store = _store()
    a = store.create("Alice", PIN_A)
    state = _unlocked()
    profiles.select(state, store.get(a))
    assert profiles.current(state, store).user_id == profiles.PREFIX + a
    access.lock(state)  # log out
    assert profiles.current(state, store) is None and access.PROFILE not in state
    state = _unlocked()
    profiles.select(state, store.get(a))
    state[access.UNLOCKED_UNTIL] = time.time() - 1  # shared-password session expired
    assert profiles.current(state, store) is None and access.PROFILE not in state
    state = _unlocked()
    profiles.select(state, store.get(a))
    profiles.clear(state)  # switch profile
    assert profiles.current(state, store) is None
    profiles.select(state, store.get(a))
    store.deactivate(a, "test-admin")
    assert profiles.current(state, store) is None


def _sidebar():
    import streamlit as st
    from s3_ui import shell

    shell.reviewer_input()
    user = shell.current_user()
    st.caption(f"USER={user.user_id if user else None}")


def test_sidebar_flow_create_switch_and_pin_for_the_target_profile(public):
    at = AppTest.from_function(_sidebar, default_timeout=60).run()
    assert not any(s.key == "profile_pick" for s in at.sidebar.selectbox)  # visitor: no list
    at.sidebar.text_input(key="access_pw").input(PASSWORD)
    at.sidebar.button(key="access_unlock").click().run()
    assert at.main.caption[-1].value == "USER=None"  # unlocked, no profile yet
    at.sidebar.text_input(key="profile_name").input("Alice")
    at.sidebar.text_input(key="profile_pin").input(PIN_A)
    at.sidebar.text_input(key="profile_pin2").input(PIN_A)
    at.sidebar.button(key="profile_create").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.main.caption[-1].value.startswith("USER=profile:")
    alice = at.main.caption[-1].value.removeprefix("USER=profile:")
    assert at.session_state.profile_pin == "" and at.session_state.profile_pin2 == ""
    at.sidebar.button(key="profile_switch").click().run()
    assert at.main.caption[-1].value == "USER=None"
    at.sidebar.selectbox(key="profile_pick").set_value(alice).run()
    at.sidebar.text_input(key="profile_pin").input(PIN_B)
    at.sidebar.button(key="profile_open").click().run()
    assert at.main.caption[-1].value == "USER=None"
    assert "not correct" in " ".join(c.value for c in at.sidebar.caption)
    at.sidebar.text_input(key="profile_pin").input(PIN_A)
    at.sidebar.button(key="profile_open").click().run()
    assert at.main.caption[-1].value == f"USER=profile:{alice}"
    at.sidebar.button(key="access_lock").click().run()  # log out
    assert at.main.caption[-1].value == "USER=None"
    rendered = repr(dict(at.session_state.filtered_state))
    assert PIN_A not in rendered and PIN_B not in rendered and PASSWORD not in rendered


# data isolation


def test_live_runs_are_isolated_per_profile_on_the_server(public):
    store = _store()
    a, b = store.create("Alice", PIN_A), store.create("Bob", PIN_B)
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    run_a = _run(runner, a, "ORCL")
    run_b = _run(runner, b, "MSFT")
    assert [r["run_id"] for r in runner.runs(a)] == [run_a]
    assert [r["run_id"] for r in runner.runs(b)] == [run_b]
    assert runner.runs("") == []  # visitor or unverified session
    assert {r["run_id"] for r in runner.runs()} == {run_a, run_b}  # admin / global checks
    assert runner.open(run_a, a)["profile_id"] == a
    for run_id, owner in ((run_b, a), (run_a, ""), ("live-X-20260101T000000Z-abcdef", a)):
        with pytest.raises(lr.LiveError, match="No such Live run"):
            runner.open(run_id, owner)
    for bad in ("../../etc/passwd", "live-../x", "", None):
        with pytest.raises(lr.LiveError, match="No such Live run"):
            runner.open(bad, a)


def test_live_requires_a_verified_profile_in_public_mode(public):
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    req = lr.Request("ORCL")
    problems = runner.preflight(req, None, "self:x", True, unlocked=True)
    assert any("profile" in p for p in problems)
    assert runner.preflight(req, None, "profile:p", True, unlocked=True, profile_id="p") == []
    with pytest.raises(lr.LiveError):
        runner.start(req, None, "self:x", "X", True, True)


def test_uat_review_records_are_isolated_per_profile(public):
    store = _store()
    a, b = store.create("Alice", PIN_A), store.create("Bob", PIN_B)
    services = {}
    for pid in (a, b):
        state = _unlocked()
        profiles.select(state, store.get(pid))
        root = access.review_root(state)
        services[pid] = rv.ReviewService(
            run_store.load_demo(RUN),
            rv.ReviewStore(root / "reviews.sqlite"),
            root=root,
            runtime="382dd147",
            identity=profiles.current(state, store),
        )
    services[a].save_decision("Q_INV_001", "approve", "Alice's note.", "Alice", True)
    assert services[a].decisions() and not services[b].decisions()
    assert services[a].audit.path != services[b].audit.path
    assert services[a].audit.verify()[0]


def test_public_visitor_cannot_open_profile_runs_through_the_url(public):
    store = _store()
    a = store.create("Alice Private", PIN_A)
    run_a = _run(lr.LiveRunner(_cfg(), runtime="382dd147"), a)
    at = AppTest.from_file(str(run_store.APP / "streamlit_app.py"), default_timeout=60)
    at.query_params["mode"] = "live"
    at.query_params["live"] = run_a
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    shown = " ".join(
        str(e.value) for e in [*at.markdown, *at.caption, *at.sidebar.caption, *at.text]
    )
    options = " ".join(str(o) for s in at.selectbox for o in s.options)
    for secret in (run_a, "Alice Private", PASSWORD, HASH):
        assert secret not in shown and secret not in options
    assert not any(s.key == "profile_pick" for s in at.sidebar.selectbox)


# persistence, admin, global controls, secrets


def test_profiles_and_history_persist_across_restarts(public):
    a = _store().create("Alice", PIN_A)
    run_a = _run(lr.LiveRunner(_cfg(), runtime="382dd147"), a)
    store, runner = _store(), lr.LiveRunner(_cfg(), runtime="382dd147")  # fresh instances
    assert store.verify(a, PIN_A) == ""
    assert [r["run_id"] for r in runner.runs(a)] == [run_a]
    assert store.audit.verify()[0]


def test_admin_inspects_everything_and_resets_pins_with_audit(public, capsys):
    store = _store()
    a = store.create("Alice", PIN_A)
    run_a = _run(lr.LiveRunner(_cfg(), runtime="382dd147"), a)
    public.delenv("S3_REVIEW_WRITES")  # a legacy run without a profile (V1.0.1 local mode)
    legacy = lr.LiveRunner(_cfg(), runtime="382dd147")
    old = legacy.start(lr.Request("MSFT"), None, "self:old", "Old", True, True)
    legacy._threads[old].join(timeout=120)
    public.setenv("S3_REVIEW_WRITES", "session")
    with pytest.raises(lr.LiveError):
        lr.LiveRunner(_cfg(), runtime="382dd147").open(old, a)  # no profile can open it

    assert admin.main(["profiles"]) == 0
    assert a in capsys.readouterr().out
    assert admin.main(["runs"]) == 0
    out = capsys.readouterr().out
    assert run_a in out and old in out and "legacy record" in out
    assert admin.main(["show-run", old]) == 0 and old in capsys.readouterr().out
    assert admin.main(["budget"]) == 0 and run_a in capsys.readouterr().out
    assert admin.main(["reviews", "--profile", a]) == 0
    assert admin.main(["--actor", "owner", "reset-pin", a]) == 0
    new_pin = capsys.readouterr().out.split(": ")[1].split()[0]
    assert len(new_pin) == 6 and new_pin.isdigit()
    assert "not correct" in store.verify(a, PIN_A) and store.verify(a, new_pin) == ""
    assert admin.main(["deactivate", a]) == 0
    assert "deactivated" in store.verify(a, new_pin)
    assert admin.main(["reactivate", a]) == 0 and store.verify(a, new_pin) == ""
    assert admin.main(["reset-pin", "no-such-profile"]) == 2
    assert admin.main(["verify-audit"]) == 0
    assert "All audit chains verified." in capsys.readouterr().out

    events = admin.admin_log(rv.var_dir()).events()
    names = [e["event"] for e in events]
    for name in ("admin.profiles", "admin.runs", "admin.show_run", "admin.reset_pin"):
        assert name in names
    assert events[names.index("admin.reset_pin")]["actor"] == "owner"
    assert events[-1]["details"]["outcome"] == "ok"
    assert any(e["details"]["outcome"] == "error" for e in events)
    profile_events = [e["event"] for e in store.audit.events()]
    for name in ("profile.created", "profile.pin_reset", "profile.deactivated"):
        assert name in profile_events
    assert "profile.reactivated" in profile_events
    for path in (rv.var_dir() / "audit").rglob("*.jsonl"):
        text = path.read_text(encoding="utf-8")
        assert new_pin not in text and PIN_A not in text


def test_global_budget_concurrency_and_duplicates_hold_across_profiles(public):
    store = _store()
    a, b = store.create("Alice", PIN_A), store.create("Bob", PIN_B)
    public.setenv("S3_MOCK_DELAY", "3")
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    run_a = runner.start(lr.Request("ORCL"), None, "profile:" + a, "A", True, True, a)
    problems = runner.preflight(lr.Request("MSFT"), None, "profile:" + b, True, True, b)
    text = " ".join(problems)
    assert "one run at a time" in text and run_a not in text  # B never sees A's run id
    runner._threads[run_a].join(timeout=120)
    problems = runner.preflight(lr.Request("ORCL"), None, "profile:" + b, True, True, b)
    text = " ".join(problems)
    assert "same request" in text and run_a not in text
    capped = lr.LiveRunner(_cfg(monthly_usd=0.10, per_run_usd=0.20), runtime="382dd147")
    problems = capped.preflight(lr.Request("MSFT"), None, "profile:" + b, True, True, b)
    assert any("Monthly Live budget" in p for p in problems)
    assert lr.LiveConfig.from_env().per_run_usd == 0.20
    assert lr.LiveConfig.from_env().monthly_usd == 5.00
    assert access.ttl_s() == 1800


def test_no_plaintext_pins_or_password_in_storage(public):
    store = _store()
    a = store.create("Alice", PIN_A)
    store.verify(a, PIN_B)
    store.verify(a, PIN_A)
    admin.main(["profiles"])
    for path in rv.var_dir().rglob("*"):
        if path.is_file():
            data = path.read_bytes()
            for secret in (PIN_A, PIN_B, PASSWORD):
                assert secret.encode() not in data, (path, secret)
