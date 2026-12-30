"""Review Center: review queue, per-question decision, reviewer notes, report approval gate, audit.

Every action goes through ReviewService (validated, stored append-only in var/reviews.sqlite, then
written to the audit trail). The saved AI result is only read. Form actions run as callbacks, so
the page always renders the stored state after the action.
"""

from __future__ import annotations

import streamlit as st

from .. import categories as cat
from .. import presentation as p
from .. import review as rv
from ..shell import (
    PAGES,
    Context,
    alert,
    badge,
    empty_state,
    esc,
    focus_question,
    html_block,
    layer,
    page_title,
    record_once,
)
from .category_view import status_badges

MET = '<span class="s3-ok">✓ Met</span>'
NOT_MET = '<span class="s3-no">✗ Not met</span>'


def ai_status(run, q: dict) -> str:
    """The status of a question as the Investigation page shows it."""
    four = cat.shown(run, q["question_id"])
    return status_badges(four) if four else badge(*p.status_label(q.get("display_status"))[:2])


def decision_badge(row: dict | None) -> str:
    if not row:
        return badge(rv.NOT_REVIEWED, "neutral")
    return badge(rv.DECISIONS[row["decision"]], rv.DECISION_TONES[row["decision"]])


def _key(svc: rv.ReviewService, *parts: str) -> str:
    return "rv:" + ":".join((svc.run_id, *parts))


def _errors() -> dict:
    return st.session_state.setdefault("_review_errors", {})


def _flash(kind: str, text: str) -> None:
    st.session_state.setdefault("_review_flash", []).append((kind, text))


def _show_flash() -> None:
    for kind, text in st.session_state.pop("_review_flash", []):
        st.toast(text, icon=":material/check_circle:" if kind == "ok" else ":material/warning:")
        if kind == "warn":
            html_block(f'<div class="s3-warning-bar" role="status">{esc(text)}</div>')


def _sync_focus() -> None:
    st.session_state.focus_q = st.session_state.review_q
    st.query_params["q"] = st.session_state.review_q


def need_reviewer() -> None:
    html_block(
        '<div class="s3-panel"><p><b>Enter your reviewer name in the sidebar</b> to open your '
        "review workspace.</p>"
        f'<p class="s3-muted">{esc(rv.IDENTITY_NOTE)} Decisions, notes and the audit trail are '
        "kept per reviewer; one reviewer does not see or change another reviewer's review.</p>"
        "</div>"
    )


def render(ctx: Context) -> None:
    page_title(
        "Review Center",
        "Human decisions on each question and on the report. The saved AI result is never changed.",
    )
    if not ctx.run:
        empty_state(ctx)
        return
    if not ctx.service:
        need_reviewer()
        return
    svc, run = ctx.service, ctx.run
    record_once(ctx, "review_center.viewed", "review_center")
    if not run.questions:
        _show_flash()
        _status_strip(svc)
        _no_question_review(svc)
        st.divider()
        audit_panel(svc)
        return
    _show_flash()
    _status_strip(svc)
    _queue(svc)
    st.divider()
    qid = focus_question(run)
    st.session_state.review_q = qid
    titles = {
        q["question_id"]: p.question_title(q["question_id"], q.get("question"))
        for q in run.questions
    }
    st.selectbox(
        "Question to review",
        list(titles),
        key="review_q",
        format_func=lambda x: f"{x} · {titles[x]}",
        on_change=_sync_focus,
    )
    st.session_state.focus_q = qid
    record_once(ctx, "question.viewed", f"q:{qid}", question=qid, page="review_center")
    q = run.question(qid)
    left, right = st.columns([6, 5])
    with left:
        _question_summary(svc, q)
        _decision_form(svc, q)
        _history(svc, qid)
    with right:
        _notes(svc, q)
    st.divider()
    _gate(svc)
    st.divider()
    audit_panel(svc)


def _status_strip(svc: rv.ReviewService) -> None:
    status = svc.report_status()
    decided = svc.decisions()
    ok, _problems = svc.audit.verify()
    html_block(
        '<div class="s3-header">'
        f'<span class="s3-field">Report {badge(status.label, status.tone)}</span>'
        f'<span class="s3-field">Questions decided <b>{len(decided)}/'
        f"{len(svc.run.questions)}</b></span>"
        f'<span class="s3-field">Audit trail '
        f"{badge('Chain intact', 'success') if ok else badge('Tampering detected', 'error')}</span>"
        f'<span class="s3-field">Workspace <b>{esc(svc.identity.label)}</b></span>'
        f'<span class="s3-field">Source <b>{esc(svc.source)}</b></span>'
        "</div>"
    )
    if svc.blocked:
        html_block(f'<div class="s3-warning-bar" role="note">{esc(svc.blocked)}</div>')


def _queue(svc: rv.ReviewService) -> None:
    decisions = svc.decisions()
    notes = svc.store.notes(svc.scope)
    rows = []
    for q in svc.run.questions:
        qid = q["question_id"]
        d = decisions.get(qid)
        cands = len(p.split_cards(q)["candidates"])
        rows.append(
            f'<tr><td class="s3-mono">{esc(qid)}</td>'
            f"<td>{esc(p.question_title(qid, q.get('question')))}</td>"
            f"<td>{ai_status(svc.run, q)}</td><td class='s3-num'>{cands}</td>"
            f"<td>{decision_badge(d)}</td><td>{esc(d['reviewer'] if d else '')}</td>"
            f"<td class='s3-num'>{sum(1 for n in notes if n['question_id'] == qid)}</td>"
            f"<td class='s3-mono'>{esc((d or {}).get('created_at', '')[:19])}</td></tr>"
        )
    html_block(
        f'<div class="s3-panel">{layer("Review queue", "human")}'
        '<table class="s3-table"><thead><tr><th>ID</th><th>Question</th><th>AI status</th>'
        '<th class="s3-num">Unauthorized candidates</th><th>Human decision</th>'
        '<th>Reviewer</th><th class="s3-num">Notes</th><th>Decided (UTC)</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )


def _question_summary(svc: rv.ReviewService, q: dict) -> None:
    four = cat.shown(svc.run, q["question_id"])
    description = "" if four else p.status_label(q.get("display_status"))[2]
    explanations = len(q.get("authorized_explanations") or [])
    cands = p.split_cards(q)["candidates"]
    reasons = "".join(
        f"<li><span class='s3-mono'>{esc(v['id'])}</span>: "
        + esc("; ".join(r["text"] for r in v["reasons"]) or "reason not recorded")
        + "</li>"
        for v in (p.candidate_view(c) for c in cands)
    )
    html_block(
        f'<div class="s3-panel">{layer("AI result (read-only)", "ai")}'
        f'<p style="margin:0 0 4px"><b>{esc(q["question_id"])}</b> {esc(q.get("question"))}</p>'
        f'<p style="margin:0 0 4px">AI status {ai_status(svc.run, q)} '
        f'<span class="s3-muted">{esc(description)}</span></p>'
        f'<p class="s3-muted" style="margin:0">Authorized explanations: {explanations} · '
        f"Unauthorized candidates: {len(cands)} · Information gaps: {len(p.gaps(q))}</p>"
        + (
            f'<div style="margin-top:6px">Why the candidates were not authorized:'
            f'<ul style="margin:2px 0 0 18px">{reasons}</ul></div>'
            if cands
            else ""
        )
        + "</div>"
    )
    if st.button(
        "Open the full evidence in Investigation", key=_key(svc, q["question_id"], "open")
    ):
        if PAGES.get("investigation"):
            st.switch_page(PAGES["investigation"])


def _save_decision(svc: rv.ReviewService, qid: str) -> None:
    k = _key(svc, qid, "decision")
    try:
        row = svc.save_decision(
            qid,
            st.session_state.get(k + ":choice"),
            st.session_state.get(k + ":note"),
            svc.identity.display_name,
            bool(st.session_state.get(k + ":ack")),
        )
    except rv.ReviewError as exc:
        _errors()[k] = exc.problems
        return
    _errors().pop(k, None)
    st.session_state[k + ":choice"] = None
    st.session_state[k + ":note"] = ""
    st.session_state[k + ":ack"] = False
    _flash("ok", f"{qid}: {rv.DECISIONS[row['decision']]} saved.")
    old = row.get("superseded_report_decision")
    if old:
        _flash(
            "warn",
            f"The report decision ({rv.DECISIONS[old['decision']]}, by {old['reviewer']}) was "
            "superseded by this change. The report is back In review; the earlier decision stays "
            "in the history and the audit trail.",
        )


def _decision_form(svc: rv.ReviewService, q: dict) -> None:
    qid = q["question_id"]
    k = _key(svc, qid, "decision")
    current = svc.decisions().get(qid)
    html_block(
        f'{layer("Human decision", "human")}<p style="margin:0 0 4px">Current: '
        f"{decision_badge(current)}"
        + (
            f' <span class="s3-muted">by {esc(current["reviewer"])} at '
            f"{esc(current['created_at'][:19])} UTC</span>"
            if current
            else ""
        )
        + "</p>"
    )
    with st.form(k, clear_on_submit=False, border=True):
        st.radio(
            "Decision",
            list(rv.DECISIONS),
            format_func=rv.DECISIONS.get,
            index=None,
            horizontal=True,
            key=k + ":choice",
        )
        st.text_area(
            "Notes (required for Reject and Further Investigation Required)",
            key=k + ":note",
            max_chars=rv.MAX_TEXT,
            height=90,
        )
        if rv.has_candidates(q):
            st.checkbox("I read why each candidate passage was not authorized.", key=k + ":ack")
        st.form_submit_button(
            "Save decision" if not current else "Save new decision (replaces the current one)",
            type="primary",
            on_click=_save_decision,
            args=(svc, qid),
        )
    if _errors().get(k):
        alert(_errors()[k])


def _history(svc: rv.ReviewService, qid: str) -> None:
    rows = svc.store.decision_history(svc.scope, qid)
    if len(rows) < 2:
        return
    with st.expander(f"Decision history ({len(rows)}; newest is current)"):
        body = "".join(
            f"<tr><td class='s3-num'>{r['id']}</td><td>{decision_badge(r)}</td>"
            f"<td>{esc(r['reviewer'])}</td><td>{esc(r['note'])}</td>"
            f"<td class='s3-mono'>{esc(r['created_at'][:19])}</td></tr>"
            for r in reversed(rows)
        )
        html_block(
            '<table class="s3-table"><thead><tr><th class="s3-num">#</th><th>Decision</th>'
            "<th>Reviewer</th><th>Notes</th><th>Time (UTC)</th></tr></thead>"
            f"<tbody>{body}</tbody></table>"
        )


def _add_note(svc: rv.ReviewService, qid: str) -> None:
    k = _key(svc, qid, "note")
    try:
        svc.add_note(
            qid,
            st.session_state.get(k + ":target"),
            st.session_state.get(k + ":category"),
            st.session_state.get(k + ":text"),
            svc.identity.display_name,
        )
    except rv.ReviewError as exc:
        _errors()[k] = exc.problems
        return
    _errors().pop(k, None)
    st.session_state[k + ":text"] = ""
    st.session_state[k + ":category"] = None
    _flash("ok", f"{qid}: note added.")


def _notes(svc: rv.ReviewService, q: dict) -> None:
    qid = q["question_id"]
    k = _key(svc, qid, "note")
    targets = rv.note_targets(svc.run, qid)
    html_block(
        layer("Reviewer notes", "human")
        + '<p class="s3-muted" style="margin:0 0 4px">Stored with the review, not in the AI '
        "result, and never sent to the model.</p>"
    )
    with st.form(k, clear_on_submit=False, border=True):
        st.selectbox("About", list(targets), format_func=targets.get, key=k + ":target")
        st.radio(
            "Category",
            list(rv.NOTE_CATEGORIES),
            format_func=rv.NOTE_CATEGORIES.get,
            index=None,
            horizontal=True,
            key=k + ":category",
        )
        st.text_area("Note", key=k + ":text", max_chars=rv.MAX_TEXT, height=80)
        st.form_submit_button("Add note", on_click=_add_note, args=(svc, qid))
    if _errors().get(k):
        alert(_errors()[k])
    notes = svc.store.notes(svc.scope, qid)
    tones = {"agree": "success", "disagree": "error", "follow_up": "warning"}
    items = "".join(
        '<div class="s3-explanation">'
        + badge(rv.NOTE_CATEGORIES[n["category"]], tones[n["category"]])
        + f' <span class="s3-muted">{esc(targets.get(n["target"], n["target"]))}</span>'
        f'<div>{esc(n["text"])}</div><div class="s3-muted">{esc(n["reviewer"])} · '
        f"{esc(n['created_at'][:19])} UTC</div></div>"
        for n in reversed(notes)
    )
    html_block(items or '<p class="s3-muted">No notes on this question yet.</p>')


def _decide_report(svc: rv.ReviewService) -> None:
    k = _key(svc, "report")
    unavailable = [n for n, _ in rv.signal_groups(svc.run)["unavailable"]]
    try:
        row = svc.decide_report(
            st.session_state.get(k + ":choice"),
            svc.identity.display_name,
            st.session_state.get(k + ":note"),
            bool(st.session_state.get(k + ":statement")),
            [n for n in unavailable if st.session_state.get(f"{k}:ack:{n}")],
        )
    except rv.ReviewError as exc:
        _errors()[k] = exc.problems
        return
    _errors().pop(k, None)
    st.session_state[k + ":choice"] = None
    st.session_state[k + ":note"] = ""
    st.session_state[k + ":statement"] = False
    _flash("ok", f"Report decision saved: {rv.DECISIONS[row['decision']]}.")


def _no_question_review(svc: rv.ReviewService) -> None:
    """A run that selected no question: the reviewer confirms the screening result explicitly."""
    g = rv.signal_groups(svc.run)
    status = svc.report_status()
    rows = [
        f"<tr><td>{badge('Flagged', 'warning')}</td><td>{esc(p.signal_label(n))}</td><td>"
        "Rule met, but no question was selected</td></tr>"
        for n in g["triggered"]
    ]
    rows += [
        f"<tr><td>{badge('Not flagged', 'neutral')}</td><td>{esc(p.signal_label(n))}</td>"
        "<td class='s3-muted'>Rule evaluated and not met</td></tr>"
        for n in g["not_triggered"]
    ]
    rows += [
        f"<tr><td>{badge('Not computable', 'warning')}</td><td>{esc(p.signal_label(n))}</td>"
        f"<td>Rule could not be evaluated. Missing: {esc(', '.join(m) or 'unknown')}</td></tr>"
        for n, m in g["unavailable"]
    ]
    current = ""
    if status.current:
        c = status.current
        current = (
            f"<p>Decision in force: {badge(status.label, status.tone)} by {esc(c['reviewer'])} "
            f"(self-entered) at {esc(c['created_at'][:19])} UTC"
            + (f" — {esc(c['note'])}" if c["note"] else "")
            + "</p>"
        )
    html_block(
        f'<div class="s3-panel">{layer("No investigation questions", "human")}'
        f"<p>Report status {badge(status.label, status.tone)}</p>{current}"
        "<p>The engine selected no question for this filing, so there is no AI answer to review. "
        "Review the screening result below. <b>Not flagged</b> means the rule was evaluated and "
        "not met; <b>Not computable</b> means an input was missing, so the rule was not "
        "evaluated and says nothing either way.</p>"
        '<table class="s3-table"><thead><tr><th>Result</th><th>Signal</th><th>Meaning</th></tr>'
        f"</thead><tbody>{''.join(rows)}</tbody></table></div>"
    )
    allowed = svc.allowed_report_decisions()
    if all(allowed.values()):
        blocked = sorted({r for reasons in allowed.values() for r in reasons})
        html_block(
            '<div class="s3-insufficient"><b>No report decision is available.</b>'
            + "".join(f"<div>• {esc(r)}</div>" for r in blocked)
            + "</div>"
        )
        return
    k = _key(svc, "report")
    options = [d for d, reasons in allowed.items() if not reasons]
    with st.form(k, clear_on_submit=False, border=True):
        st.radio(
            "Report decision",
            options,
            format_func=rv.DECISIONS.get,
            index=None,
            horizontal=True,
            key=k + ":choice",
        )
        for name, missing in g["unavailable"]:
            st.checkbox(
                f"I acknowledge that {p.signal_label(name)} could not be computed "
                f"(missing: {', '.join(missing) or 'unknown'}).",
                key=f"{k}:ack:{name}",
            )
        st.checkbox(rv.NO_QUESTION_STATEMENT, key=k + ":statement")
        st.text_area(
            "Report notes (required for Reject and Further Investigation Required)",
            key=k + ":note",
            max_chars=rv.MAX_TEXT,
            height=80,
        )
        st.form_submit_button(
            "Submit report decision", type="primary", on_click=_decide_report, args=(svc,)
        )
    if _errors().get(k):
        alert(_errors()[k])


def _gate(svc: rv.ReviewService) -> None:
    status = svc.report_status()
    rows = "".join(
        f"<tr><td>{MET if c.ok else NOT_MET}</td><td>{esc(c.label)}</td>"
        f"<td class='s3-muted'>{esc(c.detail)}</td></tr>"
        for c in svc.conditions()
    )
    current = ""
    if status.current:
        c = status.current
        current = (
            f"<p>Decision in force: {decision_badge(c)}"
            f" by {esc(c['reviewer'])} (self-entered) at {esc(c['created_at'][:19])} UTC"
            + (f" — {esc(c['note'])}" if c["note"] else "")
            + ". Changing any question decision supersedes it and reopens the review.</p>"
        )
    html_block(
        f'<div class="s3-panel">{layer("Report Approval Gate", "human")}'
        f"<p>Report status {badge(status.label, status.tone)}</p>{current}"
        '<table class="s3-table"><thead><tr><th>Status</th><th>Condition</th><th>Detail</th>'
        f"</tr></thead><tbody>{rows}</tbody></table>"
        '<p class="s3-muted" style="margin:6px 0 0">Approve needs every question approved. '
        "Reject or Further Investigation needs every question decided and a note. The reviewer "
        "name and, for Approve, the confirmation statement are checked when you submit.</p></div>"
    )
    if status.superseded:
        with st.expander(f"Superseded report decisions ({len(status.superseded)})"):
            body = "".join(
                f"<tr><td class='s3-num'>{r['id']}</td><td>{esc(rv.DECISIONS[r['decision']])}</td>"
                f"<td>{esc(r['reviewer'])}</td><td>{esc(r['note'])}</td>"
                f"<td class='s3-mono'>{esc(r['created_at'][:19])}</td></tr>"
                for r in reversed(status.superseded)
            )
            html_block(
                '<table class="s3-table"><thead><tr><th class="s3-num">#</th><th>Decision</th>'
                "<th>Reviewer</th><th>Notes</th><th>Time (UTC)</th></tr></thead>"
                f"<tbody>{body}</tbody></table>"
            )
    allowed = svc.allowed_report_decisions()
    if all(allowed.values()):
        blocked = sorted({r for reasons in allowed.values() for r in reasons})
        html_block(
            '<div class="s3-insufficient"><b>No report decision is available yet.</b>'
            + "".join(f"<div>• {esc(r)}</div>" for r in blocked)
            + "</div>"
        )
        return
    k = _key(svc, "report")
    options = [d for d, reasons in allowed.items() if not reasons]
    with st.form(k, clear_on_submit=False, border=True):
        st.radio(
            "Report decision",
            options,
            format_func=rv.DECISIONS.get,
            index=None,
            horizontal=True,
            key=k + ":choice",
        )
        st.text_area(
            "Report notes (required for Reject and Further Investigation Required)",
            key=k + ":note",
            max_chars=rv.MAX_TEXT,
            height=80,
        )
        st.checkbox(rv.APPROVAL_STATEMENT, key=k + ":statement")
        st.form_submit_button(
            "Submit report decision", type="primary", on_click=_decide_report, args=(svc,)
        )
    if allowed["approve"]:
        html_block(
            '<p class="s3-muted">Approve is not available: '
            + esc(" ".join(allowed["approve"]))
            + "</p>"
        )
    if _errors().get(k):
        alert(_errors()[k])


EVENT_LABELS = {
    "run.viewed": "Run opened",
    "review_center.viewed": "Review Center opened",
    "reports.viewed": "Reports opened",
    "question.viewed": "Question viewed",
    "question.decision_saved": "Question decision saved",
    "report.decision_superseded": "Report decision superseded",
    "note.added": "Note added",
    "report.decision_saved": "Report decision saved",
    "report.downloaded": "Download",
}


def _event_question(e: dict) -> str:
    return e.get("question_id") or (e.get("details") or {}).get("question") or ""


def audit_panel(svc: rv.ReviewService, limit: int = 200) -> None:
    ok, problems = svc.audit.verify()
    events = svc.audit.events()
    head = (
        badge("Hash chain verified: no change detected", "success")
        if ok
        else badge("Verification failed: change detected", "error")
        + "".join(f"<div class='s3-no'>{esc(x)}</div>" for x in problems[:5])
    )
    rows = "".join(
        f"<tr><td class='s3-num'>{e['seq']}</td><td class='s3-mono'>{esc(e['time'][:19])}</td>"
        f"<td>{esc(EVENT_LABELS.get(e['event'], e['event']))}</td>"
        f"<td class='s3-mono'>{esc(_event_question(e))}</td>"
        f"<td>{esc(rv.DECISIONS.get(e.get('decision') or '', ''))}</td>"
        f"<td>{esc(e.get('actor') or '')}</td>"
        f"<td class='s3-mono'>{esc(e['hash'][:12])}</td></tr>"
        for e in reversed(events[-limit:])
    )
    html_block(
        f'<div class="s3-panel">{layer("Audit Trail", "neutral")}'
        f'<p>{head} <span class="s3-muted">{len(events)} events · append-only, '
        "tamper-evident (changes are detected, not prevented) · "
        f"<span class='s3-mono'>{esc(svc.source)}/{esc(svc.audit.path.name)}</span> · "
        f"{esc(svc.identity.label)}</span></p>"
        '<table class="s3-table"><thead><tr><th class="s3-num">Seq</th><th>Time (UTC)</th>'
        "<th>Event</th><th>Question</th><th>Decision</th><th>Actor</th><th>Hash</th></tr></thead>"
        f"<tbody>{rows or '<tr><td colspan=7>No events yet.</td></tr>'}</tbody></table></div>"
    )
