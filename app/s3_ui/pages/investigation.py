"""Investigation: question list (top left), rationale (top right), findings (full width below).

The rationale panel lists every triggering signal from the question's own signal_ids, so the
signals, values,
rationale and findings always belong to the same selected question.
"""

from __future__ import annotations

import streamlit as st

from .. import answer as ans
from .. import categories as cat
from .. import charts
from .. import presentation as p
from .. import review as rv
from ..run_store import RunView
from ..shell import (
    PAGES,
    Context,
    badge,
    empty_state,
    esc,
    focus_question,
    html_block,
    layer,
    link,
    page_title,
    record_once,
)
from .answer_view import render_answer
from .category_view import render_categories, render_record, status_badges
from .review import decision_badge
from .trace_view import render_human_evidence, render_trace

NONE_ROW = "<tr><td colspan=3>None recorded</td></tr>"
MARKDOWN_TONES = {  # a radio caption takes Markdown, not HTML; theme.css sets the exact colours
    "success": ":green-badge",
    "figures": ":green",
    "warning": ":orange-badge",
    "analyst": ":gray-badge",
    "error": ":red-badge",
}


def selected_question(run: RunView) -> dict:
    ids = [q["question_id"] for q in run.questions]
    wanted = st.session_state.get("question")
    if wanted not in ids:
        wanted = focus_question(run)
    st.session_state.question = wanted
    st.session_state.focus_q = wanted
    return run.question(wanted)


def _on_pick() -> None:
    st.query_params["q"] = st.session_state.question
    st.session_state.focus_q = st.session_state.question


def render(ctx: Context) -> None:
    page_title(
        "Investigation",
        "Why each question was asked, what the filing supports, and what still needs review.",
    )
    if not ctx.run:
        empty_state(ctx)
        return
    run = ctx.run
    if not run.questions:
        html_block('<div class="s3-insufficient">No questions were selected for this run.</div>')
        return
    question = selected_question(run)
    record_once(
        ctx,
        "question.viewed",
        f"q:{question['question_id']}",
        question=question["question_id"],
        page="investigation",
    )
    decisions = ctx.service.decisions() if ctx.service else {}
    left, right = st.columns([3, 7])
    with left:
        _question_list(run, decisions)
    with right:
        _rationale(run, question)
    _findings(ctx, question, decisions)


def _review_label(decisions: dict, qid: str) -> str:
    d = decisions.get(qid)
    return rv.DECISIONS[d["decision"]] if d else rv.NOT_REVIEWED


def _caption(run: RunView, q: dict, review: str) -> str:
    qid = q["question_id"]
    four = cat.shown(run, qid)
    if four:
        label, tone = cat.OUTCOMES[cat.outcome(four)]
        return f"{MARKDOWN_TONES[tone]}[{label}] {qid} · {review}"
    return f"{qid} · AI {p.status_label(q.get('display_status'))[0]} · {review}"


def _question_list(run: RunView, decisions: dict) -> None:
    labels = {
        q["question_id"]: p.question_title(q["question_id"], q.get("question"))
        for q in run.questions
    }
    captions = [_caption(run, q, _review_label(decisions, q["question_id"])) for q in run.questions]
    html_block(layer(f"Questions ({len(run.questions)})", "neutral"))
    with st.container(key="s3_qnav"):
        st.radio(
            "Question",
            list(labels),
            key="question",
            format_func=lambda qid: labels[qid],
            captions=captions,
            label_visibility="collapsed",
            on_change=_on_pick,
        )
    if any(cat.shown(run, qid) for qid in labels):
        st.caption(cat.OUTCOME_NOTE)


def _rationale(run: RunView, question: dict) -> None:
    qid = question["question_id"]
    meta = p.rationale(qid)
    target, prior = run.periods()
    draft = (
        '<span class="s3-draft">Draft rationale text, pending developer review.</span>'
        if p.metadata_is_draft()
        else ""
    )
    signal_ids = question.get("signal_ids") or []
    html_block(
        f'<div class="s3-subtitle">{esc(meta["title"])} '
        f"{badge(meta['lens'], 'neutral')}</div>"
        + layer(f"Data · Triggering signals ({len(signal_ids)})", "data")
    )
    if not signal_ids:
        html_block(
            '<div class="s3-insufficient">No triggering signal was recorded for this '
            "question.</div>"
        )
    for sid in signal_ids:
        signal = run.signals.get(sid)
        with st.container(border=True):
            if not signal:
                html_block(f"<b>{esc(sid)}</b>: not present in this run's screening output.")
                continue
            label, tone = p.signal_status(signal.get("status"))
            html_block(
                f'<div class="s3-signal-head"><span>{esc(p.signal_label(sid))}</span>'
                f'{badge(label, tone)}</div><div class="s3-muted">'
                f"{esc((p.signal_meta()['signals'].get(sid) or {}).get('formula', ''))}</div>"
            )
            chart = charts.signal_chart(signal, prior, target)
            if chart is not None:
                st.vega_lite_chart(charts.inline_spec(chart), use_container_width=True)
            else:
                html_block('<div class="s3-muted">Not available: no value to chart.</div>')
            rows = [
                ("Screening rule", esc(p.rule_text(signal))),
                ("Observed", f'<span class="s3-mono">{esc(p.observed_text(signal))}</span>'),
                ("Result", esc(p.result_text(signal))),
            ]
            sources = signal.get("sources") or []
            if sources:
                rows.append(
                    (
                        "Source facts",
                        " · ".join(
                            link(s.get("source_url"), f"{s.get('name')} FY{s.get('fiscal_year')}")
                            for s in sources
                        ),
                    )
                )
            html_block(
                '<dl class="s3-kv">'
                + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
                + "</dl>"
            )
    html_block(
        '<div class="s3-why" style="display:grid;grid-template-columns:1fr '
        '1fr;gap:14px;margin-top:6px">'
        f"<div><h4>Why are we asking this?</h4><p>{esc(meta['why'])}</p></div>"
        f"<div><h4>Investigation objective</h4><p>{esc(meta['objective'])}</p></div></div>{draft}"
    )


def _step(run: RunView, qid: str, offset: int) -> None:
    ids = [q["question_id"] for q in run.questions]
    target = ids[(ids.index(qid) + offset) % len(ids)]
    st.session_state.question = target
    st.session_state.focus_q = target
    st.query_params["q"] = target


def _findings(ctx: Context, q: dict, decisions: dict) -> None:
    run = ctx.run
    current = decisions.get(q["question_id"])
    label, tone, description = p.status_label(q.get("display_status"))
    four = cat.shown(run, q["question_id"])
    status = f"AI analysis {badge(label, tone)}"
    note = "" if four else ans.status_note(q, description)
    if four:
        status = status_badges(four)
    ids = [x["question_id"] for x in run.questions]
    st.divider()
    head, nav = st.columns([7, 3], vertical_alignment="center")
    with head:
        html_block(
            f'<div class="s3-qhead"><span class="s3-subtitle">Investigation findings</span>'
            f'<span class="s3-mono">{esc(q["question_id"])} · question '
            f"{ids.index(q['question_id']) + 1} of {len(ids)}</span></div>"
            f'<p style="margin:0 0 2px">{esc(q.get("question"))}</p>'
            f'<div class="s3-statusline">{status} '
            f"Human review {decision_badge(current)} "
            f'<span class="s3-muted">{esc(note)}</span></div>'
        )
    with nav:
        b1, b2 = st.columns(2)
        b1.button("‹ Previous", key="q_prev", on_click=_step, args=(run, q["question_id"], -1),
                  disabled=len(ids) < 2, use_container_width=True)  # fmt: skip
        b2.button("Next ›", key="q_next", on_click=_step, args=(run, q["question_id"], 1),
                  disabled=len(ids) < 2, use_container_width=True)  # fmt: skip
    findings, trace, supplied = st.tabs(
        ["Findings and evidence", "Evidence Decision Trace", "Human-supplied evidence (planned)"]
    )
    with trace:
        render_trace(run, q)
    with supplied:
        render_human_evidence(q)
    with findings:
        _findings_body(ctx, q, current)


def _findings_body(ctx: Context, q: dict, current: dict | None) -> None:
    run = ctx.run
    four = cat.shown(run, q["question_id"])
    if four:
        render_categories(run, four, lambda i: saved_passage(run, i) if run.passage(i) else "")
        render_record(run, four, lambda i: "")
        _human_review(ctx, q, current)
        return
    if cat.enabled():
        html_block(f'<div class="s3-insufficient">{esc(cat.UNAVAILABLE)}</div>')
    render_answer(run, q)
    html_block(layer("Evidence assessment", "neutral"))
    left, right = st.columns([1, 1])
    with left:
        _requirements(q)
        _verified(run, q)
    with right:
        _explanations(run, q)
        _candidates(run, q)
    _context_leads(run, q)
    left, right = st.columns([1, 1])
    with left:
        _gaps(q)
    with right:
        _human_review(ctx, q, current)
    with st.expander("Technical details (model review)"):
        st.json(q.get("model_review") or {}, expanded=False)


def _human_review(ctx: Context, q: dict, current: dict | None) -> None:
    notes = ctx.service.store.notes(ctx.service.scope, q["question_id"]) if ctx.service else []
    detail = (
        f"<p>{decision_badge(current)} by {esc(current['reviewer'])} (self-entered) at "
        f"{esc(current['created_at'][:19])} UTC</p>"
        + (f"<p>{esc(current['note'])}</p>" if current["note"] else "")
        if current
        else "<p>Not reviewed yet.</p>"
    )
    html_block(
        f'<div class="s3-panel">{layer("Human · Review", "human")}{detail}'
        f'<p class="s3-muted">Reviewer notes on this question: {len(notes)}</p></div>'
    )
    if st.button("Review this question", key=f"review-{q['question_id']}", type="primary"):
        st.session_state.focus_q = q["question_id"]
        if PAGES.get("review"):
            st.switch_page(PAGES["review"])


def _requirements(q: dict) -> None:
    rows = []
    for r in q.get("requirements") or []:
        status = (r.get("llm_evaluation") or {}).get("status") or "not evaluated"
        tone = {"supported": "success", "partial": "warning"}.get(status, "neutral")
        rows.append(
            f"<tr><td "
            f"class='s3-mono'>{esc(r.get('requirement_id'))}</td><td>{esc(r.get('description'))}"
            f"</td><td>{badge(status, tone)}</td></tr>"
        )
    html_block(
        f'<div class="s3-panel">{layer("AI · Evidence requirements", "ai")}'
        '<table class="s3-table"><thead><tr><th>ID</th><th>Requirement</th><th>AI '
        "evaluation</th></tr>"
        f"</thead><tbody>{''.join(rows) or NONE_ROW}</tbody></table>"
        "</div>"
    )


def _verified(run: RunView, q: dict) -> None:
    rows = []
    for f in q.get("verified_findings") or []:
        value, unit = p.engine_value(f.get("value"), f.get("unit"))
        src = (f.get("source_urls") or [None])[0]
        rows.append(
            f"<tr><td>{esc(f.get('label'))}</td><td class='s3-mono'>"
            f"{esc(p.period_label(f.get('period'), run.fiscal))}</td>"
            f"<td class='s3-num s3-mono'>{esc(value)}</td><td class='s3-muted'>{esc(unit)}</td>"
            f"<td>{link(src, 'iXBRL') if src else 'Source not saved'}</td></tr>"
        )
    body = "".join(rows) or "<tr><td colspan=5>No verified figures for this question.</td></tr>"
    html_block(
        f'<div class="s3-panel">{layer("Data · Verified financial figures", "data")}'
        '<div class="s3-scroll"><table class="s3-table"><thead><tr><th>Line '
        "item</th><th>Period</th>"
        f"<th "
        f'class="s3-num">Value</th><th>Unit</th><th>Source</th></tr></thead><tbody>{body}</tbody>'
        "</table></div></div>"
    )


SEC_LINK = "Open in SEC 10-K (external)"


def saved_passage(run: RunView, evidence_id: str | None) -> str:
    """Full saved passage, readable offline; the SEC link is only a second way to read it."""
    found = run.passage(evidence_id)
    if not found:
        return (
            '<div class="s3-muted">Full passage text was not saved for this evidence ID '
            "(for example a financial-table row; see Verified financial figures).</div>"
        )
    section = " > ".join(found["section_path"]) or "Section not recorded"
    return (
        '<details class="s3-passage"><summary>Read the full saved passage (offline)</summary>'
        f'<div class="s3-muted">{esc(section)} · <span class="s3-mono">{esc(evidence_id)}</span>'
        f'</div><div class="s3-quote">{esc(found["text"])}</div></details>'
    )


def _explanations(run: RunView, q: dict) -> None:
    mode = p.answer_mode(q)
    if mode == "explained":
        blocks = []
        for e in q["authorized_explanations"]:
            sources = " · ".join(
                link(run.link_for(s.get("id")), SEC_LINK)
                + f' <span class="s3-muted s3-mono">{esc(s.get("id"))}</span>'
                for s in e.get("sources") or []
            )
            quotes = "".join(
                f'<div class="s3-quote">{esc(s.get("text"))}</div>'
                for s in e.get("sources") or []
                if s.get("text")
            )
            passages = "".join(saved_passage(run, s.get("id")) for s in e.get("sources") or [])
            blocks.append(
                f'<div class="s3-explanation"><div>{esc((e.get("claim") or {}).get("claim"))}</div>'
                f'{quotes}{passages}<div style="margin-top:4px">{sources}</div></div>'
            )
        html_block(
            f'<div class="s3-panel">{layer("AI · Authorized passages and citations", "ai")}'
            f'{"".join(blocks)}<p class="s3-muted" style="margin:6px 0 '
            f'0">{esc(p.NON_GAAP_NOTE)}</p></div>'
        )
    elif mode == "objective_only":
        html_block(
            f'<div class="s3-panel">{layer("Financial verification", "data")}'
            "<p>Every requirement is met by verified financial figures. This question asks for "
            "figures, not a narrative explanation; the answer is in Direct answer above.</p></div>"
        )
    elif q.get("question_id") in ans.OBJECTIVE:
        html_block(
            f'<div class="s3-insufficient">{layer("Financial verification", "neutral")}'
            "<p><b>Financial verification incomplete</b></p><p class='s3-muted'>This question is "
            "answered from the filing's financial statements, not from retrieved passages. "
            "Direct answer above lists which rows and checks could not be confirmed.</p></div>"
        )
    else:
        html_block(
            f'<div class="s3-insufficient">{layer("Evidence status", "neutral")}'
            f"<p><b>{esc(p.REFUSAL_TEXT)}</b></p><p "
            f'class="s3-muted">{esc(p.REFUSAL_NOTE)}</p></div>'
        )


def _candidates(run: RunView, q: dict) -> None:
    candidates = p.split_cards(q)["candidates"]
    if not candidates:
        return
    html_block(layer(f"Candidate evidence — not authorized ({len(candidates)})", "na"))
    for card in candidates:
        v = p.candidate_view(card)
        judged = ", ".join(v["judgements"]) or "not recorded"
        reasons = "".join(
            f"<li><span class='s3-mono'>{esc(r['code'])}</span>: {esc(r['text'])}</li>"
            for r in v["reasons"]
        )
        html_block(
            '<div class="s3-candidate"><div class="s3-candidate-head">NOT AUTHORIZED · '
            f'{esc(p.NOT_AUTHORIZED_NOTE)}</div><div class="s3-muted">{esc(v["section"])}</div>'
            f'<div class="s3-quote">{esc(v["excerpt"])}</div>'
            f'<div class="s3-muted">Model judgement: {esc(judged)}</div>'
            f'<div>Reason not authorized:<ul style="margin:2px 0 4px 18px">{reasons}</ul></div>'
            f"{saved_passage(run, v['id'])}"
            f"{link(run.link_for(v['id']), SEC_LINK)} "
            f'<span class="s3-muted s3-mono">{esc(v["id"])}</span></div>'
        )


def _context_leads(run: RunView, q: dict) -> None:
    context = p.split_cards(q)["context"]
    if not context:
        return
    with st.expander(f"Context leads ({len(context)}) — for locating sections only, not evidence"):
        for card in context:
            v = p.candidate_view(card)
            html_block(
                f'<div class="s3-insufficient"><div class="s3-muted">{esc(v["section"])}</div>'
                f'<div class="s3-quote">{esc(v["excerpt"])}</div>'
                f"{saved_passage(run, v['id'])}{link(run.link_for(v['id']), SEC_LINK)}</div>"
            )


def _gaps(q: dict) -> None:
    items = "".join(f'<li class="s3-gap">{esc(g)}</li>' for g in p.gaps(q))
    body = (
        f'<ul style="margin:0 0 0 18px">{items}</ul>'
        if items
        else "<p>No information gaps recorded.</p>"
    )
    html_block(
        f'<div class="s3-panel">{layer("Recorded gaps (engine text, unchanged)", "neutral")}'
        f"{body}</div>"
    )
