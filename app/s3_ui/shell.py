"""Shared page pieces: context selection, global header, disclaimer and small HTML helpers.

Every engine string placed into HTML goes through esc(); only fixed markup is unescaped.
"""

from __future__ import annotations

import html
import os
from dataclasses import dataclass

import streamlit as st

from . import presentation as p
from . import run_store, runtime_check, theme

DEMO = "Cached Demo"
LIVE = "Live Analysis"


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def link(url: str | None, label: str) -> str:
    if not url:
        return esc(label)
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'


def badge(text: str, tone: str) -> str:
    return f'<span class="s3-badge {esc(tone)}">{esc(text)}</span>'


def layer(text: str, tone: str) -> str:
    return f'<div class="s3-layer {esc(tone)}">{esc(text)}</div>'


def html_block(markup: str) -> None:
    st.markdown(f'<div class="s3">{markup}</div>', unsafe_allow_html=True)


def page_title(title: str, purpose: str) -> None:
    html_block(f'<div class="s3-title">{esc(title)}</div><p class="s3-purpose">{esc(purpose)}</p>')


@dataclass
class Context:
    mode: str
    entry: dict | None
    run: run_store.RunView | None
    runtime: runtime_check.RuntimeCheck
    error: str | None = None

    @property
    def live_enabled(self) -> bool:
        return os.environ.get("S3_LIVE_ENABLED") == "1" and self.runtime.ok


@st.cache_resource(show_spinner=False)
def _runtime() -> runtime_check.RuntimeCheck:
    return runtime_check.check()


@st.cache_data(show_spinner=False)
def _demo(ticker: str, demo_dir: str, report_sha: str) -> run_store.RunView:  # args key the cache
    return run_store.load_demo(ticker, run_store.Path(demo_dir))


def _report_sha(ticker: str) -> str:
    path = run_store.DEMO_DIR / ticker / "composer/investigation-report.json"
    return runtime_check.file_sha256(path) if path.is_file() else ""


def inject_css() -> None:
    st.markdown(f"<style>{theme.css()}</style>", unsafe_allow_html=True)


def context() -> Context:
    """Read the data source and company from the query params and session, then load the run."""
    catalog = run_store.load_catalog()
    tickers = [e["ticker"] for e in catalog]
    params = st.query_params
    if "mode" not in st.session_state:
        st.session_state.mode = LIVE if params.get("mode") == "live" else DEMO
    if "ticker" not in st.session_state:
        wanted = params.get("run")
        st.session_state.ticker = wanted if wanted in tickers else (tickers[0] if tickers else None)
    check = _runtime()
    mode = st.session_state.mode or DEMO  # a cleared segmented control falls back to the demo
    if mode == LIVE:
        return Context(LIVE, None, None, check)
    ticker = st.session_state.ticker
    entry = next((e for e in catalog if e["ticker"] == ticker), None)
    if not entry:
        return Context(DEMO, None, None, check, error="No Cached Demo data is packaged.")
    try:
        run = _demo(ticker, str(run_store.DEMO_DIR), _report_sha(ticker))
    except run_store.RunDataError as exc:
        return Context(DEMO, entry, None, check, error=str(exc))
    return Context(DEMO, entry, run, check)


def _sync_params() -> None:
    st.query_params["mode"] = "live" if st.session_state.mode == LIVE else "demo"
    if st.session_state.mode != LIVE and st.session_state.get("ticker"):
        st.query_params["run"] = st.session_state.ticker
    st.query_params.pop("q", None)
    st.session_state.pop("question", None)


def header(ctx: Context) -> None:
    catalog = run_store.load_catalog()
    tickers = [e["ticker"] for e in catalog]
    names = {
        e["ticker"]: f"{e['ticker']} · {e['company']}"
        + (" (Held-out)" if e.get("role") == "held_out" else "")
        for e in catalog
    }
    c1, c2, c3 = st.columns([2.2, 3.2, 2.6], vertical_alignment="center")
    with c1:
        html_block(
            '<div class="s3-title" style="font-size:20px;margin:0">S3 Workbench</div>'
            '<div class="s3-muted">Financial analysis review workspace</div>'
        )
    with c2:
        if ctx.mode == DEMO and tickers:
            st.selectbox(
                "Company",
                tickers,
                key="ticker",
                format_func=lambda t: names.get(t, t),
                on_change=_sync_params,
            )
        else:
            html_block('<div class="s3-muted">Company</div><div>No analysis open</div>')
    with c3:
        st.segmented_control(
            "Data source", [DEMO, LIVE], key="mode", on_change=_sync_params, selection_mode="single"
        )
    if ctx.run:
        target, prior = ctx.run.periods()
        filing = ctx.run.filing
        filing_label = f"10-K {filing.get('accession')}"
        role = p.role_label((ctx.entry or {}).get("role"))
        html_block(
            '<div class="s3-header">'
            f'<span class="s3-field">Company <b>{esc(ctx.run.company)}</b> '
            f"({esc(ctx.run.ticker)})</span>"
            f'<span class="s3-field">Periods <b class="s3-mono">{esc(target)} vs '
            f"{esc(prior)}</b></span>"
            f'<span class="s3-field">Filing {link(filing.get("source_url"), filing_label)}'
            "</span>"
            f'<span class="s3-field">Source <b>{esc(ctx.mode)}</b> · {esc(role)}</span>'
            f'<span class="s3-field">AI analysis <b>Completed</b> ({len(ctx.run.questions)} '
            f"questions)</span>"
            '<span class="s3-field">Human review <b>Not started</b></span>'
            "</div>"
        )
    html_block(f'<div class="s3-disclaimer" role="note">{esc(p.DISCLAIMER)}</div>')
    if not ctx.runtime.ok:
        html_block(
            '<div class="s3-warning-bar" role="alert"><b>Runtime check failed.</b> '
            f"{esc(ctx.runtime.reason())} Live Analysis is disabled; Cached Demo shows saved "
            f"results "
            "only.</div>"
        )


def sidebar_status(ctx: Context) -> None:
    with st.sidebar:
        st.divider()
        state = "verified" if ctx.runtime.ok else "MISMATCH"
        st.caption(f"Engine runtime {ctx.runtime.expected[:8]}: {state}")
        if p.metadata_is_draft():
            st.caption(
                "Question rationale and signal labels: draft metadata, pending developer review."
            )


def empty_state(ctx: Context) -> None:
    if ctx.error:
        st.error(f"The saved result could not be opened: {ctx.error}")
        return
    html_block(
        '<div class="s3-panel">'
        + layer("Live Analysis", "neutral")
        + "<p><b>Live Analysis is not available in this version.</b></p>"
        f'<p class="s3-muted">{esc(live_disabled_reason(ctx))}</p>'
        "<p>Open a saved result instead: switch the data source to <b>Cached Demo</b>.</p></div>"
    )


def live_disabled_reason(ctx: Context) -> str:
    reasons = [
        "Controlled Live Analysis (budget caps, concurrency lock, SEC rate limiting) is milestone "
        "M3 "
        "and is not implemented yet."
    ]
    if not ctx.runtime.ok:
        reasons.append(ctx.runtime.reason())
    return " ".join(reasons)
