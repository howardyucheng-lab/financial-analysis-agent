"""Investigation page sections: Evidence Decision Trace and the planned Human-supplied Evidence."""

from __future__ import annotations

import streamlit as st

from .. import decision_trace as dt
from ..run_store import RunView
from ..shell import badge, esc, html_block, layer


def _outcome(key: str | None) -> str:
    if not key:
        return ""
    label, tone = dt.OUTCOMES[key]
    return badge(label, tone)


def _execution(key: str) -> str:
    label, tone = dt.EXECUTION[key]
    return badge(label, tone)


def _badges(stage: dt.Stage) -> str:
    """Execution state, plus the outcome when it says something the state does not."""
    same = stage.outcome == stage.execution
    return _execution(stage.execution) + ("" if same else " " + _outcome(stage.outcome))


LEGEND = (
    "Supported · Partially Supported · Unsupported · Rejected are assessment outcomes. "
    "Skipped: the engine chose not to run the stage. Not Applicable: the stage is not part of "
    "this question's route. Unavailable: the record was not saved."
)


def render_trace(run: RunView, question: dict) -> None:
    trace = dt.build(run.folder, run.trace, question)
    html_block(
        '<div class="s3-section-head">'
        f"{layer('Evidence Decision Trace', 'ai')}"
        f'<span class="s3-muted">Route <b class="s3-mono">{esc(trace.route)}</b> · from saved '
        "execution records only; no reason is inferred or generated</span></div>"
    )
    cells = []
    for i, s in enumerate(trace.stages, 1):
        state = s.outcome or s.execution
        cells.append(
            f'<div class="s3-stage s3-state-{esc(state)}">'
            f'<div class="s3-stage-n">{i}</div>'
            f'<div class="s3-stage-title">{esc(s.title)}</div>'
            f'<div class="s3-stage-actor">{esc(s.actor)}</div>'
            f'<div class="s3-stage-badges">{_badges(s)}</div>'
            f'<div class="s3-stage-result">{esc(s.result)}</div></div>'
        )
    html_block(f'<div class="s3-trace">{"".join(cells)}</div>')
    with st.expander("Stage details: recorded reasoning and sources", expanded=True):
        for s in trace.stages:
            rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in s.details)
            html_block(
                f'<div class="s3-stage-detail"><div class="s3-stage-detail-head"><b>{esc(s.title)}'
                f"</b> {_badges(s)}"
                f'<span class="s3-muted"> · {esc(s.actor)}</span></div>'
                f'<div class="s3-stage-reason"><span class="s3-muted">Recorded reason</span> '
                f"{esc(s.reason)}</div>"
                + (f'<table class="s3-kvtable">{rows}</table>' if rows else "")
                + f'<div class="s3-source">Record: <span class="s3-mono">'
                f"{esc(s.source.replace('Q_<id>', trace.question_id))}</span></div></div>"
            )
        html_block(f'<p class="s3-muted" style="margin:4px 0 0">{esc(LEGEND)}</p>')
    _evidence_trace(run, trace)


def _evidence_trace(run: RunView, trace: dt.QuestionTrace) -> None:
    if not trace.evidence:
        html_block(
            '<p class="s3-muted">Evidence-level trace: no retrieved passage was assessed on this '
            "route.</p>"
        )
        return
    reached = [e for e in trace.evidence if e.reached]
    key = f"trace_all:{run.run_id}:{trace.question_id}"
    with st.expander(
        f"Evidence-level trace · {len(reached)} of {len(trace.evidence)} passages went past "
        "retrieval",
        expanded=False,
    ):
        show_all = st.toggle("Show every retrieved passage", key=key)
        items = trace.evidence if show_all or not reached else reached
        rows = []
        for e in items:
            steps = dt.evidence_steps(e, trace.first)
            rows.append(
                "<tr>"
                f"<td class='s3-num'>{e.index}</td>"
                f"<td><div class='s3-mono s3-small'>{esc(e.id)}</div>"
                f"<div class='s3-muted s3-small'>{esc(e.section)}</div></td>"
                + "".join(f"<td>{_outcome(k)}</td>" for _, k, _ in steps[1:])
                + "</tr>"
            )
        html_block(
            '<div class="s3-scroll"><table class="s3-table s3-evtable"><thead><tr><th>#</th>'
            f"<th>Passage</th><th>{trace.first}</th><th>SOL</th><th>Authorization</th>"
            "<th>Final R2</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
        )
        labels = {e.index: f"#{e.index} · {e.id}" for e in items}
        pick = st.selectbox(
            "Passage to trace",
            list(labels),
            format_func=labels.get,
            key=f"trace_pick:{run.run_id}:{trace.question_id}",
        )
        e = next(x for x in items if x.index == pick)
        steps = "".join(
            f'<li><div class="s3-step-head"><b>{esc(stage)}</b> {_outcome(k)}</div>'
            f'<div class="s3-step-text">{esc(text)}</div></li>'
            for stage, k, text in dt.evidence_steps(e, trace.first)
        )
        found = run.passage(e.id)
        passage = (
            f'<details class="s3-passage"><summary>Saved passage text</summary>'
            f'<div class="s3-quote">{esc(found["text"])}</div></details>'
            if found
            else '<div class="s3-muted">Passage text not saved.</div>'
        )
        html_block(f'<ol class="s3-steps">{steps}</ol>{passage}')


PLANNED = "Planned feature — not available in this version"


def render_human_evidence(question: dict) -> None:
    """Reserved section only: every input is disabled and nothing is stored or submitted."""
    qid = question["question_id"]
    with st.container(border=True):
        html_block(
            f"{layer('Human · Supplied evidence', 'human')}"
            f'<p>{badge(PLANNED, "dashed")}</p><p class="s3-muted">A reviewer will be able to '
            "add a filing passage the engine did not retrieve and ask for it to be validated. "
            "In this version the fields are disabled: nothing is stored, sent to a model or "
            "used in the report.</p>"
        )
        st.text_input("Source reference", key=f"he_src:{qid}", disabled=True,
                      placeholder="e.g. 10-K Item 7, page or section")  # fmt: skip
        st.text_area("Original evidence passage", key=f"he_text:{qid}", disabled=True, height=80)
        st.text_area("Reviewer rationale", key=f"he_why:{qid}", disabled=True, height=68)
        st.button("Submit for validation", key=f"he_submit:{qid}", disabled=True)
