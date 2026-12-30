"""M3: controlled Live Analysis with the MOCK engine (no API call, no network), budget and
concurrency controls, status handling, Cached Demo / Live isolation, per-reviewer isolation and
the identity interface. Storage in a temporary folder (conftest)."""

import base64
import hashlib
import json
import sqlite3
import sys
import threading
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


def test_a_failed_sec_download_is_explained(mock_env):
    """BC-96: the engine's own words are recognized; the reader learns that a later try can help."""
    sys.path.insert(0, str(lr.ROOT / "scripts"))
    import sec_download

    def no_answer(*args, **kwargs):
        raise TimeoutError("timed out")

    mock_env.setattr(sec_download, "PAUSES", ())
    with pytest.raises(sec_download.DownloadFailed) as failed:
        sec_download.read("https://data.sec.gov/x", "agent", no_answer)
    log = ["Traceback (most recent call last):", f"sec_download.DownloadFailed: {failed.value}"]
    mock_env.setattr(lr.LiveRunner, "log_tail", lambda self, run_id, lines=20: log)
    mock_env.setenv("S3_MOCK_SCENARIO", "fail")
    runner = lr.LiveRunner(_cfg(), runtime="382dd147")
    status = runner.wait(_run(runner))
    assert status["state"] == "failed" and "start the analysis again later" in status["message"]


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
    assert est["basis"].startswith("3 saved runs of the version now online")


def test_the_lists_leave_out_runs_made_before_v12():
    """Developer, 2026-12-30: no result of gpt-5.4-mini in a menu. Nothing is deleted, and a link
    still opens one."""

    def saved(runner, n, runtime, state="succeeded", engine="real", first_model=None):
        run_id = f"live-T{n}-20260101T000000Z-00000{n}"
        folder = runner.folder(run_id) / "output"
        folder.mkdir(parents=True)
        lr.write_json(
            folder.parent / "status.json",
            {"run_id": run_id, "state": state, "engine": engine, "runtime": runtime},
        )
        record = {"first_model": first_model} if first_model else {}
        (folder / "Q_REV_001.json").write_text(json.dumps(record), encoding="utf-8")
        return run_id

    runner = lr.LiveRunner(_cfg(engine="real"), runtime="b" * 64)
    now = saved(runner, 1, "b" * 64)
    earlier_luna = saved(runner, 2, "a" * 64, first_model="gpt-6-luna")
    mini = saved(runner, 3, "a" * 64)
    failed = saved(runner, 4, "a" * 64, state="failed")
    mock = saved(runner, 5, "b" * 64, engine="mock")
    listed = [r["run_id"] for r in runner.listed_runs()]
    assert sorted(listed) == [now, earlier_luna]
    assert mini in [r["run_id"] for r in runner.listed_runs(mini)]
    assert {mini, failed, mock} < {r["run_id"] for r in runner.public_runs()}
    tester = lr.LiveRunner(_cfg(), runtime="b" * 64)  # where the mock engine is used, it is listed
    assert mock in [r["run_id"] for r in tester.listed_runs()]


def test_the_status_file_can_be_replaced_while_it_is_read(tmp_path):
    """Windows refuses this for as long as the file is open; the final state was then lost."""
    path = tmp_path / "status.json"
    lr.write_json(path, {"state": "running"})
    reader = path.open(encoding="utf-8")
    threading.Timer(0.3, reader.close).start()
    lr.write_json(path, {"state": "succeeded"})
    assert lr.read_json(path) == {"state": "succeeded"}


def test_a_refused_file_is_tried_again_but_not_for_ever(tmp_path, monkeypatch):
    path = tmp_path / "status.json"
    lr.write_json(path, {"state": "running"})
    read_text, refusals = Path.read_text, [PermissionError(), PermissionError()]

    def refused_twice(self, **kw):
        if refusals:
            raise refusals.pop()
        return read_text(self, **kw)

    monkeypatch.setattr(Path, "read_text", refused_twice)
    assert lr.read_json(path) == {"state": "running"}

    def refused():
        raise PermissionError("locked")

    with pytest.raises(PermissionError, match="locked"):
        lr._retry(refused, 0.05)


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


# Reports with no investigation question (M4 decision 3)


def _zero_question_run(folder, triggered=False):
    import shutil

    shutil.copytree(DEMO / "ORCL-1c7a5f6b", folder)
    report_path = folder / "composer/investigation-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["questions"] = []
    report_path.write_text(json.dumps(report), encoding="utf-8")
    screening_path = folder / "screening.json"
    screening = json.loads(screening_path.read_text(encoding="utf-8"))
    signals = screening["screening"]["signals"]
    for i, sig in enumerate(signals):
        sig["status"] = "not_triggered"
        if i == 0:
            sig["status"], sig["missing"] = "unavailable", ["2026:inventory"]
        if i == 1 and triggered:
            sig["status"] = "triggered"
    screening_path.write_text(json.dumps(screening), encoding="utf-8")
    (folder / "ui-links.json").unlink(missing_ok=True)
    return run_store.load_run(folder, "live-ORCL-20261210T000000Z-000aaa")


def test_zero_question_report_needs_explicit_confirmation(tmp_path):
    from s3_ui import export

    run = _zero_question_run(tmp_path / "run")
    user = identity.SelfEnteredIdentity().current("Analyst A", {})
    svc = rv.ReviewService(run, source="live", identity=user)
    groups = rv.signal_groups(run)
    unavailable = [n for n, _ in groups["unavailable"]]
    assert len(unavailable) == 1 and len(groups["not_triggered"]) == len(run.signals) - 1
    assert svc.zero_questions and svc.report_status().state == "draft"
    with pytest.raises(rv.ReviewError) as exc:
        svc.decide_report("approve", "Analyst A", "", True, [])
    assert any("Acknowledge each signal" in p for p in exc.value.problems)
    with pytest.raises(rv.ReviewError) as exc:
        svc.decide_report("approve", "Analyst A", "", False, unavailable)
    assert "Confirm the no-question statement." in exc.value.problems
    row = svc.decide_report("approve", "Analyst A", "", True, unavailable)
    assert row["acknowledged_signals"] == unavailable[0]
    status = svc.report_status()
    assert status.state == "approved" and status.label == rv.NO_QUESTION_LABEL
    event = [e for e in svc.audit.events() if e["event"] == "report.decision_saved"][-1]
    assert event["details"]["no_question_report"] is True
    assert event["details"]["unavailable_signals_acknowledged"] == unavailable
    assert svc.audit.verify()[0]
    with pytest.raises(rv.ReviewError):  # decided once; nothing can reopen it silently
        svc.decide_report("reject", "Analyst A", "x", False, [])
    md = export.markdown_report(svc)[1].decode("utf-8")
    assert rv.NO_QUESTION_LABEL in md and "Signal not computable (not evaluated)" in md
    assert "Signals not flagged (rule evaluated, not met)" in md
    name, pkg = export.review_package(svc, {"runtime": "382dd147"})
    assert name.endswith("APPROVED.zip")


def test_zero_question_report_can_be_returned_with_a_note(tmp_path):
    run = _zero_question_run(tmp_path / "run")
    svc = rv.ReviewService(run, source="live")
    with pytest.raises(rv.ReviewError):
        svc.decide_report("further_investigation", "Analyst A", "", False, [])
    svc.decide_report("further_investigation", "Analyst A", "Inventory data missing.", False)
    assert svc.report_status().state == "further_investigation"


def test_flagged_signal_without_question_cannot_be_approved(tmp_path):
    run = _zero_question_run(tmp_path / "run", triggered=True)
    svc = rv.ReviewService(run, source="live")
    assert all(svc.allowed_report_decisions().values())
    assert not svc.conditions()[0].ok


def test_m3_report_decisions_table_gains_the_acknowledgement_column(tmp_path):
    path = tmp_path / "m3.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TABLE report_decisions (id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT"
            " NULL, source TEXT NOT NULL DEFAULT 'demo', user_id TEXT NOT NULL DEFAULT"
            " 'local:default', decision TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', reviewer"
            " TEXT NOT NULL, identity_verified INTEGER NOT NULL DEFAULT 0, statement_confirmed"
            " INTEGER NOT NULL DEFAULT 0, based_on_decision_id INTEGER NOT NULL, report_sha256"
            " TEXT NOT NULL, created_at TEXT NOT NULL)"
        )
    rv.ReviewStore(path)
    with closing(sqlite3.connect(path)) as db:
        cols = {r[1] for r in db.execute("PRAGMA table_info(report_decisions)")}
    assert "acknowledged_signals" in cols


def test_zero_question_review_in_the_page(tmp_path, mock_env):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    run_id = "live-ORCL-20261210T000000Z-000aaa"
    folder = lr.run_folder(run_id)
    folder.mkdir(parents=True)
    _zero_question_run(folder / "output")
    lr.write_json(
        folder / "status.json",
        {
            "run_id": run_id,
            "state": "succeeded",
            "engine": "real",
            "request": {"ticker": "ORCL", "questions": [], "fingerprint": "ORCL|auto"},
            "operator": "Analyst A",
            "started_at": "2026-12-10T00:00:00+00:00",
            "finished_at": "2026-12-10T00:01:09+00:00",
            "per_run_limit_usd": 0.2,
            "ledger": {"calls": 0, "committed_usd": 0.0},
        },
    )
    at = AppTest.from_function(_page, args=("review",), default_timeout=60)
    at.session_state["mode"] = "Live Analysis"
    at.session_state["live_run"] = run_id
    at.session_state["reviewer"] = "Analyst A"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown)
    assert "No investigation questions" in text and "Not computable" in text
    assert "Not flagged" in text
    k = f"rv:{run_id}:report"
    at.radio(key=k + ":choice").set_value("approve")
    at.checkbox(key=k + ":statement").check()
    next(b for b in at.button if b.label == "Submit report decision").click().run()
    assert "Acknowledge each signal" in " ".join(m.value for m in at.markdown)
    ack = next(c for c in at.checkbox if c.key.startswith(k + ":ack:"))
    ack.check()
    at.radio(key=k + ":choice").set_value("approve")
    at.checkbox(key=k + ":statement").check()
    next(b for b in at.button if b.label == "Submit report decision").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert rv.NO_QUESTION_LABEL in " ".join(m.value for m in at.markdown)


def test_the_default_per_run_limit_fits_the_saved_runs_and_can_be_overridden(monkeypatch):
    monkeypatch.delenv("S3_LIVE_PER_RUN_USD", raising=False)
    assert lr.LiveConfig().per_run_usd == lr.LiveConfig.from_env().per_run_usd == 0.27
    monkeypatch.setenv("S3_LIVE_PER_RUN_USD", "0.50")  # the value of the public demo
    assert lr.LiveConfig.from_env().per_run_usd == 0.50
    start = (lr.ROOT / "app/tools/start_live.ps1").read_text(encoding="utf-8-sig")
    assert 'else { "0.27" }' in start  # the start script shows the limit that is in force
