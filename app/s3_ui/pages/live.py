"""Overview, Live mode: start a controlled Live run, follow it, and list earlier Live runs."""

from __future__ import annotations

import streamlit as st

from .. import live_runner as lr
from .. import presentation as p
from ..shell import Context, alert, badge, esc, html_block, layer, runner


def _errors() -> dict:
    return st.session_state.setdefault("_live_errors", {})


def _start(ctx_user, runtime_ok: bool) -> None:
    live = runner()
    request = lr.Request(
        (st.session_state.get("live_ticker") or "").strip().upper(),
        list(st.session_state.get("live_questions") or []),
    )
    try:
        run_id = live.start(
            request,
            st.session_state.get("live_code"),
            ctx_user.user_id if ctx_user else None,
            ctx_user.display_name if ctx_user else None,
            runtime_ok,
        )
    except lr.LiveError as exc:
        _errors()["start"] = exc.problems
        st.session_state.live_code = ""  # never keep a typed code after a refusal
        return
    _errors().pop("start", None)
    st.session_state.live_code = ""
    st.session_state.live_run = run_id
    st.query_params["live"] = run_id


def panel(ctx: Context) -> None:
    live = runner()
    cfg = live.cfg
    if ctx.live_status:
        if ctx.live_status["state"] == "running":
            _follow(ctx.live_status["run_id"])
        else:
            _status_panel(ctx.live_status)
        return
    mock = (
        f"<p>{badge('MOCK engine', 'warning')} The operator selected the mock engine: runs make no "
        "API calls and their results are copies of saved Cached Demo results.</p>"
        if cfg.engine == "mock"
        else ""
    )
    est = lr.estimate()
    day = lr.now().date().isoformat()
    left = max(cfg.daily_usd - live.budget.committed(day) / 1e9, 0)
    active = live.active()
    html_block(
        f'<div class="s3-panel">{layer("Live Analysis", "neutral")}{mock}'
        '<table class="s3-table"><thead><tr><th>Cost control</th><th class="s3-num">USD</th>'
        "<th>What it means</th></tr></thead><tbody>"
        f"<tr><td>Estimated cost (guide only)</td><td class='s3-num'>"
        f"{est['min_usd']:.3f}–{est['max_usd']:.3f}</td><td>Range of {esc(est['basis'])}. "
        "Not a limit.</td></tr>"
        f"<tr><td><b>Per-run hard limit</b></td><td class='s3-num'><b>{cfg.per_run_usd:.2f}</b>"
        "</td><td>Enforced before every model request: a request is not sent if the committed "
        "cost plus its worst-case reservation would pass the limit. The run then stops with "
        "“Stopped at budget limit”.</td></tr>"
        f"<tr><td>Daily limit</td><td class='s3-num'>{cfg.daily_usd:.2f}</td><td>Today (UTC) "
        f"USD {left:.4f} left. A run starts only if its full per-run limit is available.</td></tr>"
        "</tbody></table>"
        f'<p class="s3-muted" style="margin:6px 0 0">One run at a time'
        f"{' (a run is in progress: ' + esc(active['run_id']) + ')' if active else ''}; "
        f"the same request cannot be repeated within {cfg.duplicate_window_s // 60} minutes; "
        f"time limit {_duration(cfg.timeout_s)}.</p></div>"
    )
    with st.form("live-start", border=True):
        st.text_input("Ticker", key="live_ticker", max_chars=10, placeholder="e.g. ORCL")
        st.multiselect(
            "Questions (leave empty to let the engine select)",
            list(p.question_meta()["questions"]),
            key="live_questions",
        )
        st.text_input("Operator access code", key="live_code", type="password")
        st.form_submit_button(
            "Run Live Analysis",
            type="primary",
            on_click=_start,
            args=(ctx.user, ctx.runtime.ok),
        )
    if _errors().get("start"):
        alert(_errors()["start"])
    _history(live)


def _status_panel(status: dict) -> None:
    label, tone = lr.STATES[status["state"]]
    ledger = status.get("ledger") or {}
    mock = badge("MOCK engine", "warning") + " " if status.get("engine") == "mock" else ""
    elapsed = status.get("elapsed_s")
    if elapsed is None and status.get("finished_at"):
        elapsed = int(
            (
                lr.datetime.fromisoformat(status["finished_at"])
                - lr.datetime.fromisoformat(status["started_at"])
            ).total_seconds()
        )
    rows = [
        ("State", f"{mock}{badge(label, tone)}"),
        ("Ticker", esc(status["request"]["ticker"])),
        ("Questions", esc(", ".join(status["request"]["questions"]) or "selected by the engine")),
        ("Operator", esc(f"{status.get('operator')} (self-entered, not verified)")),
        ("Started (UTC)", esc(status["started_at"])),
        ("Finished (UTC)", esc(status.get("finished_at") or "—")),
        ("Elapsed", esc(f"{elapsed} s" if elapsed is not None else "—")),
        ("Model requests", esc(ledger.get("calls"))),
        (
            "Spent (ledger)",
            esc(
                f"USD {ledger.get('charged_usd', 0):.4f} settled + "
                f"{ledger.get('in_flight_usd', 0):.4f} reserved in flight"
            ),
        ),
        ("Per-run hard limit", esc(f"USD {status['per_run_limit_usd']:.2f}")),
        ("Exit code", esc(status.get("exit_code"))),
    ]
    body = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows)
    message = f'<p class="s3-muted">{esc(status["message"])}</p>' if status.get("message") else ""
    final = (
        "<p>This run did not succeed: there is no report to review, and it cannot be approved. "
        "Saved outputs and the log stay in the run folder.</p>"
        if status["state"] in lr.FINAL and status["state"] != "succeeded"
        else ""
    )
    html_block(
        f'<div class="s3-panel">{layer("Live run " + status["run_id"], "neutral")}'
        f'<table class="s3-table"><tbody>{body}</tbody></table>{message}{final}</div>'
    )
    tail = runner().log_tail(status["run_id"])
    if tail:
        with st.expander("Engine log (last lines; lines matching sensitive patterns are hidden)"):
            st.code("\n".join(tail), language=None)


def _duration(seconds: int) -> str:
    return f"{seconds // 60} minutes" if seconds >= 120 else f"{seconds} seconds"


def _follow(run_id: str) -> None:
    """The status panel refreshes every 2 s while the run is in progress."""

    @st.fragment(run_every=2)
    def poll() -> None:
        status = runner().status(run_id)
        if status["state"] != "running":
            st.rerun()
        _status_panel(status)
        ledger = status.get("ledger") or {}
        st.caption(
            f"Running for {status.get('elapsed_s')} s · {ledger.get('calls')} model requests "
            f"· USD {ledger.get('committed_usd', 0):.4f} committed of "
            f"{status['per_run_limit_usd']:.2f}. Other pages stay usable."
        )

    poll()


def _history(live: lr.LiveRunner) -> None:
    runs = live.runs()
    rows = "".join(
        f"<tr><td class='s3-mono'>{esc(r['run_id'])}</td><td>{esc(r['request']['ticker'])}</td>"
        f"<td>{badge(*lr.STATES[r['state']])}"
        f"{' ' + badge('MOCK', 'warning') if r.get('engine') == 'mock' else ''}</td>"
        f"<td class='s3-num'>{(r.get('ledger') or {}).get('committed_usd', 0):.4f}</td>"
        f"<td>{esc(r.get('operator'))}</td></tr>"
        for r in runs[:20]
    )
    html_block(
        f'<div class="s3-panel">{layer("Live run history", "neutral")}'
        '<table class="s3-table"><thead><tr><th>Run</th><th>Ticker</th><th>State</th>'
        '<th class="s3-num">USD committed</th><th>Operator</th></tr></thead>'
        f"<tbody>{rows or '<tr><td colspan=5>No Live runs yet.</td></tr>'}</tbody></table></div>"
    )
