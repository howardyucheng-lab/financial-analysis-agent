"""Shared page pieces: context selection, global header, disclaimer and small HTML helpers.

Every engine string placed into HTML goes through esc(); only fixed markup is unescaped.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

import streamlit as st

from . import access, identity, live_runner, profiles, review, run_store, runtime_check, theme
from . import presentation as p

PAGES: dict = {}  # url_path -> st.Page, filled by streamlit_app.py (for st.switch_page)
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

    service: review.ReviewService | None = None
    user: identity.Identity | None = None
    live_status: dict | None = None  # Live mode: the selected run's status

    @property
    def source(self) -> str:
        return "live" if self.mode == LIVE else "demo"

    @property
    def live_enabled(self) -> bool:
        return runner().cfg.enabled and self.runtime.ok


@st.cache_resource(show_spinner=False)
def _runtime() -> runtime_check.RuntimeCheck:
    return runtime_check.check()


@st.cache_data(show_spinner=False)
def _demo(run_id: str, demo_dir: str, report_sha: str) -> run_store.RunView:  # args key the cache
    return run_store.load_demo(run_id, run_store.Path(demo_dir))


def _report_sha(run_id: str) -> str:
    path = run_store.DEMO_DIR / run_id / "composer/investigation-report.json"
    return runtime_check.file_sha256(path) if path.is_file() else ""


@st.cache_resource(show_spinner=False)
def _store(path: str) -> review.ReviewStore:
    return review.ReviewStore(run_store.Path(path))


@st.cache_resource(show_spinner=False)
def _runner(var: str, runtime: str) -> live_runner.LiveRunner:
    return live_runner.LiveRunner(runtime=runtime)


def runner() -> live_runner.LiveRunner:
    check = _runtime()
    return _runner(str(review.var_dir()), check.actual or check.expected)


def _service(
    run: run_store.RunView,
    check: runtime_check.RuntimeCheck,
    user: identity.Identity | None,
    source: str = "demo",
    blocked: str | None = None,
) -> review.ReviewService | None:
    if user is None:  # no reviewer workspace until a reviewer is identified
        return None
    root = access.review_root(st.session_state)  # sandbox, UAT or (locally) var_dir()
    store = _store(str(root / "reviews.sqlite"))
    return review.ReviewService(
        run,
        store,
        root=root,
        runtime=check.actual or check.expected,
        source=source,
        identity=user,
        blocked=blocked,
    )


@st.cache_resource(show_spinner=False)
def _profiles(var: str) -> profiles.ProfileStore:
    return profiles.ProfileStore(run_store.Path(var) / "profiles.sqlite")


def profile_store() -> profiles.ProfileStore:
    return _profiles(str(review.var_dir()))


def profile_mode() -> bool:
    """Public deployment, unlocked with the shared password: identity comes from a profile."""
    return profiles.enabled() and access.is_unlocked(st.session_state)


def live_owner() -> str | None:
    """Whose Live runs this session may list and open: None = all (local mode); otherwise the
    PIN-verified profile id, or "" (owns nothing) for visitors and unverified sessions."""
    if not profiles.enabled():
        return None
    user = profiles.current(st.session_state, profile_store()) if profile_mode() else None
    return user.user_id.removeprefix(profiles.PREFIX) if user else ""


def current_user() -> identity.Identity | None:
    if profile_mode():
        return profiles.current(st.session_state, profile_store())
    try:
        headers = dict(st.context.headers)
    except Exception:  # noqa: BLE001 - no request context (tests)
        headers = {}
    return identity.provider().current(st.session_state.get("reviewer"), headers)


def _sync_reviewer() -> None:
    st.session_state.reviewer = st.session_state.reviewer_box
    st.session_state.pop("_audit_seen", None)


def reviewer_input() -> None:
    """Sidebar: who is reviewing. Each reviewer has a separate review workspace."""
    with st.sidebar:
        if identity.provider().name == "self_entered" and profile_mode():
            st.caption(access.workspace_label(st.session_state))
            access_panel()
            profile_panel()
        elif identity.provider().name == "self_entered":
            if "reviewer_box" not in st.session_state:
                st.session_state.reviewer_box = st.session_state.get("reviewer", "")
            st.text_input(
                "Reviewer name",
                key="reviewer_box",
                on_change=_sync_reviewer,
                max_chars=80,
                help=review.IDENTITY_NOTE,
            )
            st.caption("Self-entered, not verified. Each name has its own review workspace.")
            if access.mode():
                st.caption(access.workspace_label(st.session_state))
                access_panel()
        else:
            user = current_user()
            st.caption(f"Signed in: {user.label}" if user else "Not signed in.")


def _headers() -> dict:
    try:
        return dict(st.context.headers)
    except Exception:  # noqa: BLE001 - no request context (tests)
        return {}


def _unlock() -> None:
    password = st.session_state.get("access_pw")
    st.session_state.access_pw = ""  # never keep the typed password
    st.session_state.access_error = access.unlock(
        st.session_state, password, access.client_ip(_headers())
    )
    st.session_state.pop("_audit_seen", None)


def _lock() -> None:
    access.lock(st.session_state)
    st.session_state.pop("_audit_seen", None)


def access_panel() -> None:
    """Sidebar: unlock UAT review records and Live Analysis with the shared access password."""
    if not access.configured():
        return
    if access.is_unlocked(st.session_state):
        st.caption("Unlocked for this session (it expires automatically).")
        st.button("Lock", on_click=_lock, key="access_lock")
        return
    st.text_input("Access password (UAT and Live)", key="access_pw", type="password")
    st.button("Unlock", on_click=_unlock, key="access_unlock")
    if st.session_state.get("access_error"):
        st.caption(st.session_state.access_error)


NEW_PROFILE = "__new_profile__"


def _forget_profile_views() -> None:
    for key in ("_audit_seen", "live_run", "live_pick", "question", "focus_q"):
        st.session_state.pop(key, None)
    st.query_params.pop("live", None)


def _profile_fields() -> dict:
    """Read the typed values once and clear them: PINs never stay in the session."""
    values = {k: st.session_state.get(k) for k in ("profile_name", "profile_pin", "profile_pin2")}
    for key in ("profile_pin", "profile_pin2"):
        st.session_state[key] = ""
    return values


def _create_profile() -> None:
    typed = _profile_fields()
    if not access.is_unlocked(st.session_state):
        st.session_state.profile_error = "Unlock with the access password first."
        return
    store = profile_store()
    try:
        profile_id = store.create(
            typed["profile_name"], typed["profile_pin"], typed["profile_pin2"]
        )
    except profiles.ProfileError as exc:
        st.session_state.profile_error = str(exc)
        return
    st.session_state.profile_error = ""
    st.session_state.profile_name = ""
    _forget_profile_views()
    profiles.select(st.session_state, store.get(profile_id))


def _open_profile() -> None:
    typed = _profile_fields()
    pick = st.session_state.get("profile_pick")
    if not access.is_unlocked(st.session_state):
        st.session_state.profile_error = "Unlock with the access password first."
        return
    store = profile_store()
    reason = store.verify(pick, typed["profile_pin"]) if pick else "Choose a profile."
    st.session_state.profile_error = reason
    if not reason:
        _forget_profile_views()
        profiles.select(st.session_state, store.get(pick))


def _switch_profile() -> None:
    profiles.clear(st.session_state)
    _forget_profile_views()
    st.session_state.profile_error = ""


def profile_panel() -> None:
    """Sidebar, after the shared password: choose a profile (PIN) or create one."""
    store = profile_store()
    user = profiles.current(st.session_state, store)
    if user:
        st.caption(f"Profile: {user.display_name} (PIN verified, not an identity check).")
        st.button("Switch profile", on_click=_switch_profile, key="profile_switch")
    else:
        names = store.names()
        labels = {NEW_PROFILE: "New profile\u2026", **dict(names)}
        st.selectbox(
            "Profile",
            [NEW_PROFILE] + [pid for pid, _ in names],
            key="profile_pick",
            format_func=lambda pid: labels.get(pid, pid),
        )
        if st.session_state.get("profile_pick", NEW_PROFILE) == NEW_PROFILE:
            st.text_input("Profile name (a nickname is fine)", key="profile_name", max_chars=40)
            st.text_input("New 6-digit PIN", key="profile_pin", type="password", max_chars=6)
            st.text_input("Repeat the PIN", key="profile_pin2", type="password", max_chars=6)
            st.button("Create profile", on_click=_create_profile, key="profile_create")
        else:
            st.text_input("PIN", key="profile_pin", type="password", max_chars=6)
            st.button("Open profile", on_click=_open_profile, key="profile_open")
        if st.session_state.get("profile_error"):
            st.caption(st.session_state.profile_error)
    st.caption(profiles.NOTE)


def record_once(ctx: Context, event: str, key: str, **details) -> None:
    """Write a view event once per browser session (reruns do not repeat it)."""
    if not ctx.service:
        return
    seen = st.session_state.setdefault("_audit_seen", set())
    if (ctx.service.run_id, key) in seen:
        return
    seen.add((ctx.service.run_id, key))
    ctx.service.record(event, actor=ctx.service.identity.display_name, **details)


def focus_question(run: run_store.RunView) -> str | None:
    """The question selected on Investigation or Review Center (shared across pages)."""
    ids = [q["question_id"] for q in run.questions]
    wanted = st.session_state.get("focus_q") or st.query_params.get("q")
    return wanted if wanted in ids else (ids[0] if ids else None)


def inject_css() -> None:
    st.markdown(f"<style>{theme.css()}</style>", unsafe_allow_html=True)


def context() -> Context:
    """Read the data source and company from the query params and session, then load the run."""
    catalog = run_store.load_catalog()
    run_ids = [e["run_id"] for e in catalog]
    params = st.query_params
    if "mode" not in st.session_state:
        st.session_state.mode = LIVE if params.get("mode") == "live" else DEMO
    if st.session_state.get("run") not in run_ids:
        wanted = params.get("run")
        st.session_state.run = wanted if wanted in run_ids else (run_ids[0] if run_ids else None)
    check = _runtime()
    user = current_user()
    mode = st.session_state.mode or DEMO  # a cleared segmented control falls back to the demo
    if mode == LIVE:
        return _live_context(check, user)
    run_id = st.session_state.run
    entry = next((e for e in catalog if e["run_id"] == run_id), None)
    if not entry:
        return Context(DEMO, None, None, check, error="No Cached Demo data is packaged.")
    try:
        run = _demo(run_id, str(run_store.DEMO_DIR), _report_sha(run_id))
    except run_store.RunDataError as exc:
        return Context(DEMO, entry, None, check, error=str(exc))
    ctx = Context(DEMO, entry, run, check, service=_service(run, check, user), user=user)
    record_once(
        ctx,
        "run.viewed",
        "run",
        source="Cached Demo",
        produced_by_runtime=entry.get("runtime"),
        role=entry.get("role"),
        report_sha256=run.report_sha256,
    )
    return ctx


def _live_context(check: runtime_check.RuntimeCheck, user) -> Context:
    """Live mode: the selected Live run (var/runs), never Cached Demo data."""
    live = runner()
    owner = live_owner()
    wanted = st.session_state.get("live_run") or st.query_params.get("live")
    try:  # checked on the server: another profile's run id is treated as unknown
        status = live.open(wanted, owner) if wanted else None
    except live_runner.LiveError:
        status = None
        st.query_params.pop("live", None)
    wanted = status["run_id"] if status else None
    st.session_state.live_run = wanted
    if not wanted:
        return Context(LIVE, None, None, check, user=user)
    entry = live_runner.live_entry(status)
    if status["state"] != "succeeded":
        return Context(LIVE, entry, None, check, user=user, live_status=status)
    try:
        run = run_store.load_run(live_runner.run_folder(wanted) / "output", wanted)
    except run_store.RunDataError as exc:
        return Context(LIVE, entry, None, check, error=str(exc), user=user, live_status=status)
    entry["company"] = run.company
    ctx = Context(
        LIVE,
        entry,
        run,
        check,
        service=_service(run, check, user, "live"),
        user=user,
        live_status=status,
    )
    record_once(ctx, "run.viewed", "run", source="Live Analysis", engine=status.get("engine"))
    return ctx


def _sync_live_run() -> None:
    choice = st.session_state.live_pick
    st.session_state.live_run = None if choice == NEW_RUN else choice
    if st.session_state.live_run:
        st.query_params["live"] = st.session_state.live_run
    else:
        st.query_params.pop("live", None)
    st.session_state.pop("question", None)
    st.session_state.pop("focus_q", None)


NEW_RUN = "__new__"


def _sync_params() -> None:
    st.query_params["mode"] = "live" if st.session_state.mode == LIVE else "demo"
    if st.session_state.mode != LIVE and st.session_state.get("run"):
        st.query_params["run"] = st.session_state.run
    st.query_params.pop("q", None)
    st.session_state.pop("question", None)
    st.session_state.pop("focus_q", None)


def header(ctx: Context) -> None:
    catalog = run_store.load_catalog()
    run_ids = [e["run_id"] for e in catalog]
    names = {e["run_id"]: p.run_option_label(e) for e in catalog}
    bar = st.container(key="s3_topbar")
    c1, c2, c3 = bar.columns([1.45, 4.3, 2.25], vertical_alignment="center", gap="small")
    with c1:
        html_block(
            '<div class="s3-brand"><span class="s3-brand-name">S3 Workbench</span>'
            '<span class="s3-brand-sub">Financial analysis review</span></div>'
        )
    with c2:
        if ctx.mode == DEMO and run_ids:
            st.selectbox(
                "Saved result (company · runtime · role)",
                run_ids,
                key="run",
                format_func=lambda t: names.get(t, t),
                on_change=_sync_params,
                label_visibility="collapsed",
            )
        elif ctx.mode == LIVE:
            runs = runner().runs(live_owner())
            options = [NEW_RUN] + [r["run_id"] for r in runs]
            labels = {r["run_id"]: live_option_label(r) for r in runs}
            labels[NEW_RUN] = "New Live analysis\u2026"
            st.session_state.live_pick = st.session_state.get("live_run") or NEW_RUN
            st.selectbox(
                "Live run (ticker \u00b7 started \u00b7 state)",
                options,
                key="live_pick",
                format_func=lambda r: labels.get(r, r),
                on_change=_sync_live_run,
                label_visibility="collapsed",
            )
        else:
            html_block('<div class="s3-brand-sub">No analysis open</div>')
    with c3:
        st.segmented_control(
            "Data source",
            [DEMO, LIVE],
            key="mode",
            on_change=_sync_params,
            selection_mode="single",
            label_visibility="collapsed",
        )
    if ctx.run:
        target, prior = ctx.run.periods()
        filing = ctx.run.filing
        filing_label = f"10-K {filing.get('accession')}"
        role = p.role_label((ctx.entry or {}).get("role"))
        html_block(
            '<div class="s3-header">'
            f'<span class="s3-field s3-company"><b>{esc(ctx.run.company)}</b> '
            f"({esc(ctx.run.ticker)})</span>"
            f'<span class="s3-field">Periods <b class="s3-mono">{esc(target)} vs '
            f"{esc(prior)}</b></span>"
            f'<span class="s3-field">Filing {link(filing.get("source_url"), filing_label)}'
            "</span>"
            f'<span class="s3-field">Source <b>{esc(ctx.mode)}</b> · {esc(role)}</span>'
            f'<span class="s3-field">AI analysis <b>Completed</b> ({len(ctx.run.questions)} '
            f"questions)</span>"
            f'<span class="s3-field">Human review <b>{esc(review_summary(ctx))}</b></span>'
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


def live_option_label(status: dict) -> str:
    mock = " \u00b7 MOCK" if status.get("engine") == "mock" else ""
    state = live_runner.STATES[status["state"]][0]
    started = status["started_at"][:16]
    return f"{status['request']['ticker']} · {started} UTC · {state}{mock}"


def review_summary(ctx: Context) -> str:
    if not ctx.service:
        return "Enter a reviewer name" if not ctx.user else "Not started"
    status = ctx.service.report_status()
    decided = len(ctx.service.decisions())
    return f"{status.label} ({decided}/{len(ctx.run.questions)} decided)"


def alert(problems: list[str]) -> None:
    """Form errors, announced to screen readers; the form keeps what was typed."""
    items = "".join(f"<li>{esc(x)}</li>" for x in problems)
    html_block(f'<div class="s3-alert" role="alert"><ul>{items}</ul></div>')


def sidebar_status(ctx: Context) -> None:
    with st.sidebar:
        st.divider()
        state = "verified" if ctx.runtime.ok else "MISMATCH"
        st.caption(f"Engine runtime {ctx.runtime.expected[:8]}: {state}")
        cfg = runner().cfg
        live = "on" if ctx.live_enabled else "off"
        engine = " (MOCK engine, no API calls)" if cfg.engine == "mock" else ""
        st.caption(f"Live Analysis: {live}{engine}")
        if p.metadata_is_draft():
            st.caption(
                "Question rationale and signal labels: draft metadata, pending developer review."
            )


def empty_state(ctx: Context) -> None:
    if ctx.error:
        st.error(f"The result could not be opened: {ctx.error}")
        return
    if ctx.mode == LIVE and ctx.live_status:
        status = ctx.live_status
        label, tone = live_runner.STATES[status["state"]]
        html_block(
            f'<div class="s3-panel">{layer("Live Analysis", "neutral")}'
            f"<p>{esc(status['run_id'])} {badge(label, tone)}</p>"
            f'<p class="s3-muted">{esc(status.get("message") or "")} Open Overview for the run '
            "status. A run that did not succeed has no report to review and cannot be "
            "approved.</p></div>"
        )
        return
    html_block(
        '<div class="s3-panel">'
        + layer("Live Analysis", "neutral")
        + "<p><b>No Live run is open.</b></p>"
        '<p class="s3-muted">Start one on Overview (Live Analysis panel) or pick a run in the '
        "header. Cached Demo results are not shown in Live mode.</p></div>"
    )


def live_disabled_reason(ctx: Context) -> str:
    reasons = []
    if not runner().cfg.enabled:
        reasons.append("Live Analysis is turned off by the operator (S3_LIVE_ENABLED).")
    if not ctx.runtime.ok:
        reasons.append(ctx.runtime.reason())
    return " ".join(reasons)
