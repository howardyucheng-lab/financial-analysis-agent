"""M3: controlled Live Analysis with the MOCK engine (no API call, no network), budget and
concurrency controls, status handling, Cached Demo / Live isolation, per-reviewer isolation and
the identity interface. Storage in a temporary folder (conftest)."""

import base64
import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest
from s3_ui import identity, live_entry, run_store
from s3_ui import live_runner as lr
from s3_ui import review as rv

CODE = "test-access-code"
DEMO = Path(run_store.DEMO_DIR)


def _cfg(**kw):
    base = dict(
        enabled=True,
        access_code_sha256=hashlib.sha256(CODE.encode()).hexdigest(),
        engine="mock",
        timeout_s=60,
        duplicate_window_s=600,
        daily_usd=1.00,
    )
    base.update(kw)
    return lr.LiveConfig(**base)


@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("S3_MOCK_DELAY", "0.01")
    monkeypatch.setenv("S3_MOCK_SCENARIO", "success")
    return monkeypatch


def _run(runner, ticker="ORCL", questions=(), user="self:a"):
    return runner.start(lr.Request(ticker, list(questions)), CODE, user, "Analyst A", True)


def _tree(folder):
    return {
        str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


# Identity


def test_self_entered_identity_is_not_verified_and_folds_case_and_spaces():
    a = identity.SelfEnteredIdentity().current("  Analyst   A ", {})
    b = identity.SelfEnteredIdentity().current("analyst a", {})
    assert a.user_id == b.user_id == "self:analyst a" and a.key == b.key
    assert a.verified is False and "not verified" in a.label
    assert identity.SelfEnteredIdentity().current("   ", {}) is None


def test_azure_easy_auth_interface_reads_principal_headers(monkeypatch):
    claims = {"claims": [{"typ": "name", "val": "Dana Reviewer"}]}
    headers = {
        "X-MS-CLIENT-PRINCIPAL-ID": "00000000-1111",
        "X-MS-CLIENT-PRINCIPAL": base64.b64encode(json.dumps(claims).encode()).decode(),
    }
    user = identity.AzureEasyAuthIdentity().current("typed name is ignored", headers)
    assert user.user_id == "entra:00000000-1111" and user.display_name == "Dana Reviewer"
    assert user.verified is True
    assert identity.AzureEasyAuthIdentity().current("x", {}) is None  # not signed in
    assert identity.provider().name == "self_entered"  # default
    monkeypatch.setenv("S3_IDENTITY_PROVIDER", "azure_easy_auth")
    assert identity.provider().name == "azure_easy_auth"


# Per-reviewer and per-source review isolation


def test_reviews_are_isolated_per_reviewer_and_per_source():
    run = run_store.load_demo("VZ-bb9bd377")
    a = identity.SelfEnteredIdentity().current("Analyst A", {})
    b = identity.SelfEnteredIdentity().current("Analyst B", {})
    svc_a = rv.ReviewService(run, identity=a)
    svc_b = rv.ReviewService(run, identity=b)
    svc_live = rv.ReviewService(run, identity=a, source="live")
    for q in run.questions:
        svc_a.save_decision(q["question_id"], "approve", "", "Analyst A", rv.has_candidates(q))
    svc_a.decide_report("approve", "Analyst A", "", True)
    svc_a.add_note("Q_NET_001", "question", "follow_up", "A's note", "Analyst A")
    assert svc_a.report_status().state == "approved"
    for other in (svc_b, svc_live):
        assert other.decisions() == {} and other.store.notes(other.scope) == []
        assert other.report_status().state == "draft"
        assert other.audit.events() == []
    paths = {svc_a.audit.path, svc_b.audit.path, svc_live.audit.path}
    assert len(paths) == 3
    assert "demo" in svc_a.audit.path.parts and "live" in svc_live.audit.path.parts
    record = svc_a.audit.events()[0]
    assert record["workspace"] == a.key and record["identity_verified"] is False
    assert svc_a.audit.verify()[0] and svc_b.audit.verify()[0]
    with pytest.raises(ValueError):
        rv.ReviewService(run, source="elsewhere")


def test_m2_review_database_is_migrated_to_the_local_demo_workspace(tmp_path):
    path = tmp_path / "old.sqlite"
    with closing(sqlite3.connect(path)) as db, db:  # M2 schema: no source / user_id columns
        db.execute(
            "CREATE TABLE decisions (id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,"
            " question_id TEXT NOT NULL, decision TEXT NOT NULL, note TEXT, reviewer TEXT,"
            " identity_verified INTEGER NOT NULL DEFAULT 0, candidates_acknowledged INTEGER"
            " NOT NULL DEFAULT 0, created_at TEXT NOT NULL)"
        )
        db.execute(
            "INSERT INTO decisions (run_id, question_id, decision, reviewer, created_at)"
            " VALUES ('VZ-bb9bd377','Q_NET_001','reject','Old','2026-12-01')"
        )
    store = rv.ReviewStore(path)
    old = store.current_decisions(("VZ-bb9bd377", "demo", identity.LOCAL.user_id))
    assert old["Q_NET_001"]["decision"] == "reject"
    with pytest.raises(sqlite3.DatabaseError):  # still append-only after the migration
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("UPDATE decisions SET decision='approve'")


# Hard limit: the engine's own spending gate with the Workbench limit


def test_engine_gate_refuses_a_request_that_could_pass_the_per_run_limit(tmp_path):
    sys.path.insert(0, str(live_entry.SCRIPTS))
    import httpx
    import s3_acceptance_budget as budget

    ledger = budget.Ledger(tmp_path / "l.sqlite", limit=live_entry.nanos(0.20))
    sent = []

    def fake(client, request, **kw):
        sent.append(request)
        return httpx.Response(200, json={"usage": {}}, request=request)

    def ask(cap):
        request = httpx.Request(
            "POST",
            "https://api.openai.com/v1/chat/completions",
            json={"model": "gpt-6.2-sol", "max_completion_tokens": cap, "messages": []},
        )
        return budget.gated_send(fake, ledger, "test", None, request)

    ask(8000)  # unknown usage is charged at the reserved worst case
    with pytest.raises(budget.BudgetStop):
        while True:
            ask(8000)
    assert len(sent) >= 1
    total = lr.ledger_summary(tmp_path / "l.sqlite")["committed_usd"]
    assert total <= 0.20  # never more than the hard limit is committed


def test_live_entry_limit_and_child_routing(tmp_path):
    with pytest.raises(SystemExit):
        live_entry.main(["--ledger", str(tmp_path / "l"), "--limit-usd", "2", "--stage", "x",
                         "graph"])  # fmt: skip
    args = live_entry.parse(
        ["--ledger", str(tmp_path / "l"), "--limit-usd", "0.2", "--stage", "s", "one-click", "X"]
    )
    sys.path.insert(0, str(live_entry.SCRIPTS))
    import s3_acceptance_budget as budget

    graph = str(live_entry.SCRIPTS / "run_s3_graph.py")
    cmd = live_entry.child_command(args, [sys.executable, graph, "--ticker", "X"])
    assert cmd[1].endswith("live_entry.py") and cmd[cmd.index("--limit-usd") + 1] == "0.2"
    assert cmd[-3:] == ["graph", "--ticker", "X"]
    with pytest.raises(budget.BudgetStop):
        live_entry.child_command(args, [sys.executable, "other.py"])


# Live runs with the MOCK engine: states


def test_successful_mock_run_is_isolated_from_cached_demo(mock_env):
    before = _tree(DEMO)
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    run_id = _run(runner)
    assert run_id.startswith("live-ORCL-")
    status = runner.wait(run_id)
    assert status["state"] == "succeeded" and status["exit_code"] == 0
    assert 0 < status["ledger"]["committed_usd"] <= 0.20 and status["ledger"]["calls"] == 6
    folder = lr.run_folder(run_id)
    assert folder.parent == lr.runs_dir() and (folder / "output" / "MOCK.txt").is_file()
    run = run_store.load_run(folder / "output", run_id)
    assert run.run_id == run_id and run.questions
    assert _tree(DEMO) == before  # Cached Demo data is never written
    assert runner.active() is None and not runner.lock_path.exists()
    events = [e["event"] for e in runner.audit.events()]
    assert events == ["live.run_started", "live.run_finished"] and runner.audit.verify()[0]
    entry = lr.live_entry(status)
    assert entry["role"] == "live_mock" and "No analysis was performed" in entry["equivalence"]
    day = lr.now().date().isoformat()
    assert runner.budget.committed(day) == live_entry.nanos(status["ledger"]["committed_usd"])


@pytest.mark.parametrize(
    "scenario, state, code",
    [("fail", "failed", 2), ("budget", "budget_exceeded", live_entry.BUDGET_STOP_EXIT)],
)
def test_failed_and_budget_stopped_runs(mock_env, scenario, state, code):
    mock_env.setenv("S3_MOCK_SCENARIO", scenario)
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    status = runner.wait(_run(runner))
    assert status["state"] == state and status["exit_code"] == code and status["message"]
    assert status["ledger"]["committed_usd"] <= 0.20
    assert runner.active() is None


def test_timeout_stops_the_whole_process_tree(mock_env):
    import time

    mock_env.setenv("S3_MOCK_SCENARIO", "timeout")
    runner = lr.LiveRunner(_cfg(timeout_s=4), runtime="382dd147")
    run_id = _run(runner)
    status = runner.wait(run_id, timeout=60)
    assert status["state"] == "timeout" and "time limit" in status["message"]
    beat = lr.run_folder(run_id) / "output" / "heartbeat.txt"
    assert beat.is_file()
    first = beat.read_text()
    time.sleep(1.5)
    assert beat.read_text() == first  # the grandchild was stopped as well


def test_running_status_shows_progress_and_blocks_a_second_run(mock_env):
    mock_env.setenv("S3_MOCK_SCENARIO", "timeout")
    runner = lr.LiveRunner(_cfg(timeout_s=30), runtime="382dd147")
    run_id = _run(runner)
    status = runner.status(run_id)
    assert status["state"] == "running" and "elapsed_s" in status
    problems = runner.preflight(lr.Request("UNP"), CODE, "self:b", True)
    assert any("one run at a time" in p for p in problems)
    with pytest.raises(lr.LiveError):
        _run(runner, "UNP", user="self:b")
    lr.kill_tree(runner._threads[run_id]._args[1])  # stop the mock early
    assert runner.wait(run_id)["state"] in lr.FINAL


# Preflight controls


def test_preflight_refusals(mock_env):
    runner = lr.LiveRunner(_cfg(enabled=False), runtime="382dd147")
    req = lr.Request("ORCL")
    assert any("turned off" in p for p in runner.preflight(req, CODE, "self:a", True))
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    assert any("runtime check failed" in p for p in runner.preflight(req, CODE, "self:a", False))
    assert any("not correct" in p for p in runner.preflight(req, "wrong", "self:a", True))
    assert any("reviewer name" in p for p in runner.preflight(req, CODE, None, True))
    assert any("ticker" in p for p in runner.preflight(lr.Request("orcl;rm"), CODE, "x", True))
    bad = lr.Request("ORCL", ["Q_NOPE"])
    assert any("Unknown question" in p for p in runner.preflight(bad, CODE, "x", True))
    no_code = lr.LiveRunner(_cfg(access_code_sha256=""), runtime="382dd147")
    assert any("No operator access code" in p for p in no_code.preflight(req, CODE, "x", True))
    assert runner.preflight(req, CODE, "self:a", True) == []
    with pytest.raises(lr.LiveError):
        runner.start(req, "wrong", "self:a", "Analyst A", True)
    refused = [e for e in runner.audit.events() if e["event"] == "live.run_refused"]
    assert refused and "wrong" not in json.dumps(refused)  # the typed code is never logged


def test_duplicate_request_is_refused_within_the_window(mock_env):
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    first = _run(runner, "ORCL", ["Q_NET_001"])
    runner.wait(first)
    problems = runner.preflight(lr.Request("ORCL", ["Q_NET_001"]), CODE, "self:b", True)
    assert any("same request" in p and first in p for p in problems)
    other = runner.preflight(lr.Request("ORCL", ["Q_CA_001"]), CODE, "self:b", True)
    assert other == []  # a different question set is a different request


def test_daily_budget_insufficient(mock_env):
    runner = lr.LiveRunner(_cfg(daily_usd=0.30, duplicate_window_s=0), runtime="382dd147")
    runner.wait(_run(runner))
    # about USD 0.03 spent: 0.27 left, a second run fits; reserve a third run's 0.20
    runner.budget.reserve("live-X-20260101T000000Z-000000", "x", live_entry.nanos(0.20), 10**12)
    problems = runner.preflight(lr.Request("UNP"), CODE, "self:a", True)
    assert any(p.startswith("Budget insufficient") for p in problems)
    with pytest.raises(lr.LiveError, match="Budget insufficient"):
        _run(runner, "UNP")


def test_estimate_is_separate_from_the_hard_limit():
    est = lr.estimate()
    assert est["min_usd"] < est["max_usd"] < _cfg().per_run_usd
    assert "saved E2E runs" in est["basis"]


def test_interrupted_run_is_closed_after_a_server_restart(mock_env):
    runner = lr.LiveRunner(_cfg(timeout_s=1), runtime="382dd147")
    run_id = "live-ORCL-20260101T000000Z-abcdef"
    folder = lr.run_folder(run_id)
    folder.mkdir(parents=True)
    lr.write_json(
        folder / "status.json",
        {
            "run_id": run_id,
            "state": "running",
            "engine": "mock",
            "request": {"ticker": "ORCL", "questions": [], "fingerprint": "ORCL|auto"},
            "operator": "A",
            "started_at": "2026-01-01T00:00:00+00:00",
            "per_run_limit_usd": 0.2,
        },
    )
    assert runner.status(run_id)["state"] == "interrupted"


# Streamlit: the Live panel and a Live review (AppTest, no network)


def _page(page):
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path.cwd() / "app"))
    from s3_ui import shell
    from s3_ui.pages import overview, review

    ctx = shell.context()
    {"overview": overview.render, "review": review.render}[page](ctx)


def test_live_panel_runs_the_mock_and_reviews_are_kept_apart(mock_env):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    mock_env.setenv("S3_LIVE_ENABLED", "1")
    mock_env.setenv("S3_LIVE_ENGINE", "mock")
    mock_env.setenv("S3_LIVE_ACCESS_CODE_SHA256", hashlib.sha256(CODE.encode()).hexdigest())
    at = AppTest.from_function(_page, args=("overview",), default_timeout=60)
    at.session_state["mode"] = "Live Analysis"
    at.session_state["reviewer"] = "Analyst A"
    at.run()
    text = " ".join(m.value for m in at.markdown)
    assert "Estimated cost (guide only)" in text and "Per-run hard limit" in text
    assert "MOCK engine" in text and "No Live runs yet" in text
    at.text_input(key="live_ticker").input("ORCL")
    at.text_input(key="live_code").input(CODE)
    at.button[0].click().run()
    assert not at.exception, [e.value for e in at.exception]
    run_id = at.session_state["live_run"]
    from s3_ui import shell

    shell._runner.clear()
    status = lr.LiveRunner(runtime="382dd147").wait(run_id)
    assert status["state"] == "succeeded"

    at = AppTest.from_function(_page, args=("overview",), default_timeout=60)
    at.session_state["mode"] = "Live Analysis"
    at.session_state["live_run"] = run_id
    at.session_state["reviewer"] = "Analyst A"
    at.run()
    text = " ".join(m.value for m in at.markdown)
    assert "Live run · saved run folder" in text and "Cached Demo · read-only" not in text
    assert "None s" not in text and "Workbench ledger" in text

    at = AppTest.from_function(_page, args=("review",), default_timeout=60)
    at.session_state["mode"] = "Live Analysis"
    at.session_state["live_run"] = run_id
    at.session_state["reviewer"] = "Analyst A"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown)
    assert "Source <b>live</b>" in text and "Review queue" in text
    user = identity.SelfEnteredIdentity().current("Analyst A", {})
    live_svc = rv.ReviewService(
        run_store.load_run(lr.run_folder(run_id) / "output", run_id), source="live", identity=user
    )
    q = live_svc.run.questions[0]
    live_svc.save_decision(q["question_id"], "approve", "", "Analyst A", True)
    demo_svc = rv.ReviewService(run_store.load_demo("ORCL-1c7a5f6b"), identity=user)
    assert demo_svc.decisions() == {} and len(live_svc.decisions()) == 1
