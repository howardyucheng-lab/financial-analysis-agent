"""Phase 1 enhancements: Evidence Decision Trace, the planned Human-supplied Evidence section and
historical filing selection (MOCK engine, synthetic SEC fixture; no network, no API call)."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from s3_ui import decision_trace as dt
from s3_ui import filings, run_store
from s3_ui import live_runner as lr

DEMO = Path(run_store.DEMO_DIR)
CODE = "test-access-code"
RUNS = sorted(p for p in DEMO.iterdir() if p.is_dir())

# Synthetic SEC data (not real filings): ORCL with four annual 10-Ks, an amendment, a
# duplicate report date and a non-HTML document, to exercise the one-click's filing rule.
SUBMISSIONS = {
    "filings": {
        "recent": {
            "form": ["10-K", "10-Q", "10-K/A", "10-K", "10-K", "10-K", "10-K", "10-K"],
            "reportDate": [
                "2026-05-31",
                "2026-02-28",
                "2025-05-31",
                "2025-05-31",
                "2025-05-31",
                "2024-05-31",
                "2023-05-31",
                "2022-05-31",
            ],
            "filingDate": [
                "2026-06-20",
                "2026-03-10",
                "2025-08-01",
                "2025-06-18",
                "2025-06-10",
                "2024-06-20",
                "2023-06-20",
                "2022-06-21",
            ],
            "accessionNumber": [
                "0000000001-26-000001",
                "0000000001-26-000002",
                "0000000001-25-000009",
                "0000000001-25-000003",
                "0000000001-25-000002",
                "0000000001-24-000001",
                "0000000001-23-000001",
                "0000000001-22-000001",
            ],
            "primaryDocument": [
                "orcl-20260531.htm",
                "q.htm",
                "a.htm",
                "orcl-20250531.htm",
                "older-20250531.htm",
                "orcl-20240531.htm",
                "orcl-20230531.htm",
                "orcl-20220531.pdf",
            ],
        }  # fmt: skip
    }
}
FIXTURE = {
    "company_tickers": {"0": {"cik_str": 1341439, "ticker": "ORCL", "title": "ORACLE CORP"}},
    "submissions": {"1341439": SUBMISSIONS},
}


@pytest.fixture
def sec(tmp_path, monkeypatch):
    path = tmp_path / "sec.json"
    path.write_text(json.dumps(FIXTURE), encoding="utf-8")
    monkeypatch.setenv("S3_SEC_FIXTURE", str(path))
    return path


@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("S3_MOCK_DELAY", "0.01")
    monkeypatch.setenv("S3_MOCK_SCENARIO", "success")
    return monkeypatch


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


# Evidence Decision Trace


def _traces():
    for folder in RUNS:
        run = run_store.load_run(folder)
        for q in run.questions:
            yield folder, run, q, dt.build(folder, run.trace, q)


def test_trace_builds_for_every_saved_question_with_six_stages():
    seen = 0
    for _folder, _run, _q, t in _traces():
        seen += 1
        assert t.record_found
        luna = _folder.name.endswith("-2d77e3b4")  # V1.2: the first model is named as recorded
        first = "LUNA " if luna else "MINI "
        if t.route in dt.ROUTE_NOTE:  # no model was called, so none is named
            first, t_first = "", t.stages[1]
            assert (t_first.execution, t_first.actor) == ("not_applicable", "AI · not used")
        assert [s.title for s in t.stages] == [h[1].replace("MINI ", first) for h in dt.STAGE_HEADS]
        for s in t.stages:
            assert s.execution in dt.EXECUTION
            assert s.outcome is None or s.outcome in dt.OUTCOMES
            assert s.reason and s.source
        for e in t.evidence:
            assert e.final in dt.OUTCOMES
            assert all(k in dt.OUTCOMES for _, k, _ in dt.evidence_steps(e))
    assert seen >= 25


def test_trace_reasons_are_copied_from_the_records_not_written():
    for folder, _run, q, t in _traces():
        rec = dt.load_record(folder, q["question_id"])
        stages = {s.key: s for s in t.stages}
        mini = ((rec.get("mini") or {}).get("parsed") or {}).get("requirement_evaluations")
        if mini:
            r2 = next(r for r in mini if r["requirement_id"] == "R2")
            assert stages["mini"].reason == r2["reason"]
            assert stages["mini"].outcome == dt.norm_status(r2["status"])
        sol = (rec.get("sol") or {}).get("parsed")
        if sol:
            assert stages["sol"].reason == sol["reason"]
            assert stages["sol"].execution == "executed"
        r2 = next(r for r in rec["registry"]["requirements"] if r["requirement_id"] == "R2")
        assert stages["final"].reason == r2["llm_evaluation"]["reason"]


def test_trace_routes_and_specific_outcomes():
    def get(run, qid):
        folder = DEMO / run
        view = run_store.load_run(folder)
        return dt.build(folder, view.trace, view.question(qid))

    rec = get("UNP-1c7a5f6b", "Q_OCF_003")  # objective reconciliation
    assert rec.route == "reconciliation"
    assert [s.execution for s in rec.stages[:5]] == ["not_applicable"] * 5
    assert rec.stages[5].execution == "executed"
    reg = get("ORCL-1c7a5f6b", "Q_CA_001")  # structured registry
    assert reg.route == "registry" and reg.stages[0].execution == "executed"
    assert reg.stages[1].outcome == "not_applicable"
    sol = get("MDLZ-da2f8ed9", "Q_OPM_001")  # escalated to SOL
    assert sol.stages[2].result == "Escalated to SOL" and sol.stages[3].execution == "executed"
    skip = get("MDLZ-da2f8ed9", "Q_NPM_001")  # not escalated
    assert skip.stages[3].outcome == "skipped" and "did not escalate" in skip.stages[3].reason
    rej = get("VZ-1c7a5f6b", "Q_REV_001")  # authorization veto
    assert rej.stages[4].outcome == "rejected"
    assert "unconfirmed_financial_scope" in rej.stages[4].reason
    vetoed = [e for e in rej.evidence if e.final == "rejected"]
    assert vetoed and vetoed[0].authorization["role"] is None
    ok = get("VZ-bb9bd377", "Q_NET_001")
    assert any(e.final == "supported" and e.in_final for e in ok.evidence)


def test_trace_without_a_saved_record_is_unavailable(tmp_path):
    folder = tmp_path / "run"
    shutil.copytree(DEMO / "UNP-1c7a5f6b", folder)
    (folder / "Q_NET_001.json").unlink()
    run = run_store.load_run(folder)
    t = dt.build(folder, run.trace, run.question("Q_NET_001"))
    assert not t.record_found
    assert {s.execution for s in t.stages} == {"unavailable"}
    assert {s.reason for s in t.stages} == {dt.NOT_RECORDED}


def _investigation(question):
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path.cwd() / "app"))
    import streamlit as st
    from s3_ui import shell
    from s3_ui.pages import investigation

    st.session_state.question = question
    investigation.render(shell.context())


def test_investigation_page_shows_trace_and_disabled_human_evidence():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_function(_investigation, args=("Q_OPM_001",), default_timeout=60)
    at.session_state["run"] = "MDLZ-da2f8ed9"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    text = " ".join(m.value for m in at.markdown)
    for title in [h[1] for h in dt.STAGE_HEADS]:
        assert title in text
    assert "Evidence Decision Trace" in text and "Planned feature" in text
    planned = [w for w in list(at.text_input) + list(at.text_area) if w.key.startswith("he_")]
    assert len(planned) == 3 and all(w.disabled for w in planned)
    assert next(b for b in at.button if b.label == "Submit for validation").disabled


# Historical filing selection


def test_filing_list_follows_the_one_click_rule(sec):
    cik, name, plans = filings.choices("ORCL")
    assert (cik, name) == (1341439, "ORACLE CORP")
    current = [p.current.report_date for p in plans]
    assert current == ["2026-05-31", "2025-05-31", "2024-05-31"]  # 10-K only, .htm only
    assert plans[1].current.accession == "0000000001-25-000003"  # latest filed for that date
    assert [p.prior.report_date for p in plans] == ["2025-05-31", "2024-05-31", "2023-05-31"]
    with pytest.raises(filings.FilingError):
        filings.choices("NOPE")


def test_specified_filing_uses_the_engine_graph_entry(sec, tmp_path):
    plan = filings.choices("ORCL")[2][1]
    cmd = lr.engine_command(_cfg(engine="real"), tmp_path / "l", tmp_path / "o", "ORCL",
                            ["Q_CA_001"], plan.to_dict())  # fmt: skip
    assert cmd[1].endswith("live_entry.py") and "graph" in cmd and "one-click" not in cmd
    tail = cmd[cmd.index("graph") + 1 :]
    assert tail == [
        "--ticker", "ORCL", "--cik", "1341439", "--accession", "0000000001-25-000003",
        "--stem", "orcl-20250531", "--filed", "2025-06-18", "--current", "2025-05-31",
        "--prior", "2024-05-31", "--output", str(tmp_path / "o"), "--questions", "Q_CA_001",
    ]  # fmt: skip
    latest = lr.engine_command(_cfg(engine="real"), tmp_path / "l", tmp_path / "o", "ORCL", [])
    assert "one-click" in latest and "graph" not in latest


def test_preflight_checks_the_selected_filing(sec):
    runner = lr.LiveRunner(_cfg())
    plan = filings.choices("ORCL")[2][1].to_dict()
    problems = runner.preflight(lr.Request("SBUX", [], plan), CODE, "self:a", True)
    assert any("belongs to ORCL" in p for p in problems)
    bad = json.loads(json.dumps(plan))
    bad["prior"]["report_date"] = "2026-01-01"
    problems = runner.preflight(lr.Request("ORCL", [], bad), CODE, "self:a", True)
    assert any("not in order" in p for p in problems)


def test_mock_run_with_a_specified_filing_keeps_budget_and_duplicate_controls(sec, mock_env):
    runner = lr.LiveRunner(_cfg(per_run_usd=0.20, daily_usd=0.25), runtime="382dd147")
    plans = filings.choices("ORCL")[2]
    run_id = runner.start(lr.Request("ORCL", [], plans[1].to_dict()), CODE, "self:a", "A", True)
    status = runner.wait(run_id)
    assert status["state"] == "succeeded" and status["engine"] == "mock"
    assert status["filing_check"]["ok"] is None and "MOCK" in status["filing_check"]["note"]
    sent = json.loads((runner.folder(run_id) / "output/mock-request.json").read_text("utf-8"))
    assert sent["target"] == "graph"
    args = sent["args"]
    assert args[args.index("--accession") + 1] == "0000000001-25-000003"
    assert args[args.index("--current") + 1] == "2025-05-31"
    assert args[args.index("--prior") + 1] == "2024-05-31"
    assert 0 < status["ledger"]["committed_usd"] <= 0.20  # the real spending gate ran
    events = [json.loads(x) for x in (runner.var / "audit/live/_operations.jsonl").open("r")]
    started = [e for e in events if e["event"] == "live.run_started"][-1]
    assert started["details"]["filing"]["accession"] == "0000000001-25-000003"
    # same filing again within the window: refused; the latest filing is a different request
    with pytest.raises(lr.LiveError) as exc:
        runner.start(lr.Request("ORCL", [], plans[1].to_dict()), CODE, "self:a", "A", True)
    assert any("same request" in p for p in exc.value.problems)
    other = runner.start(lr.Request("ORCL", []), CODE, "self:a", "A", True)
    assert runner.wait(other)["state"] == "succeeded"
    # daily 0.25, per run 0.20: after two settled runs (~0.03 each) under 0.20 is left
    with pytest.raises(lr.LiveError) as exc:
        runner.start(lr.Request("ORCL", [], plans[2].to_dict()), CODE, "self:a", "A", True)
    assert any(p.startswith("Budget insufficient") for p in exc.value.problems)


def test_mock_budget_stop_with_a_specified_filing(sec, mock_env):
    mock_env.setenv("S3_MOCK_SCENARIO", "budget")
    runner = lr.LiveRunner(_cfg(per_run_usd=0.05))
    plan = filings.choices("ORCL")[2][0].to_dict()
    status = runner.wait(runner.start(lr.Request("ORCL", [], plan), CODE, "self:a", "A", True))
    assert status["state"] == "budget_exceeded"
    assert status["ledger"]["committed_usd"] <= 0.05 and "filing_check" not in status


def _plan_for(folder):
    report = json.loads((folder / "composer/investigation-report.json").read_text("utf-8"))
    fiscal = report["fiscal_metadata"]
    prior_url = fiscal["prior"]["source_url"]
    digits = prior_url.split("/")[-2]
    prior_acc = f"{digits[:10]}-{digits[10:12]}-{digits[12:]}"
    return {
        "ticker": report["ticker"],
        "cik": 1,
        "company": "x",
        "current": {"accession": report["filing"]["accession"],
                    "report_date": fiscal["target"]["period_end"],
                    "filing_date": report["filing"]["filing_date"], "primary_document": "a.htm"},
        "prior": {"accession": prior_acc, "report_date": fiscal["prior"]["period_end"],
                  "filing_date": "2025-01-01", "primary_document": "b.htm"},
    }  # fmt: skip


def test_filing_check_after_a_real_run(tmp_path):
    folder = DEMO / "UNP-1c7a5f6b"
    plan = _plan_for(folder)
    check = filings.verify_output(plan, folder)
    assert check["ok"] is True and check["fiscal_year"] == 2025
    plan["current"]["report_date"] = "2024-12-31"
    bad = filings.verify_output(plan, folder)
    assert bad["ok"] is False
    assert [r["check"] for r in bad["checks"] if not r["ok"]] == ["Period end"]


def test_real_run_that_analysed_another_filing_is_marked_failed(tmp_path):
    runner = lr.LiveRunner(_cfg(engine="real"))
    run_id = "live-UNP-20261210T000000Z-000bbb"
    folder = runner.folder(run_id)
    shutil.copytree(DEMO / "UNP-1c7a5f6b", folder / "output")
    plan = _plan_for(folder / "output")
    plan["current"]["accession"] = "0000000009-25-000009"
    lr.write_json(folder / "status.json", {"request": {"filing": plan}})
    state, message = runner._check_filing(run_id, folder / "output", "succeeded", None)
    assert state == "failed" and "10-K accession" in message
    saved = json.loads((folder / "status.json").read_text("utf-8"))
    assert saved["filing_check"]["ok"] is False


def _overview():
    import sys as _sys
    from pathlib import Path as _Path

    _sys.path.insert(0, str(_Path.cwd() / "app"))
    from s3_ui import shell
    from s3_ui.pages import overview

    overview.render(shell.context())


def test_live_panel_specific_year_flow(sec, mock_env):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    mock_env.setenv("S3_LIVE_ENABLED", "1")
    mock_env.setenv("S3_LIVE_ENGINE", "mock")
    mock_env.setenv("S3_LIVE_ACCESS_CODE_SHA256", hashlib.sha256(CODE.encode()).hexdigest())
    at = AppTest.from_function(_overview, default_timeout=60)
    at.session_state["mode"] = "Live Analysis"
    at.session_state["reviewer"] = "Analyst A"
    at.run()
    at.text_input(key="live_ticker").input("ORCL")
    at.radio(key="live_filing_mode").set_value("A specific fiscal year").run()
    next(b for b in at.button if b.label.startswith("Look up annual filings")).click().run()
    assert not at.exception, [e.value for e in at.exception]
    at.selectbox(key="live_filing_pick").set_value(1).run()
    text = " ".join(m.value for m in at.markdown)
    assert "Filing to analyse" in text and "0000000001-25-000003" in text
    assert "ORACLE CORP" in text and "2024-05-31" in text
    at.text_input(key="live_code").input(CODE)
    next(b for b in at.button if b.label == "Run Live Analysis").click().run()
    assert not at.exception, [e.value for e in at.exception]
    run_id = at.session_state["live_run"]
    from s3_ui import shell

    status = shell.runner().wait(run_id)
    assert status["request"]["filing"]["current"]["report_date"] == "2025-05-31"
    assert status["state"] == "succeeded"
