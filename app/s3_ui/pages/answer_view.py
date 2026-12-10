"""Direct Answer panel (see answer.py for where each part comes from)."""

from __future__ import annotations

from .. import answer as ans
from .. import presentation as p
from ..decision_trace import load_record
from ..run_store import RunView
from ..shell import badge, esc, html_block, layer, link

ORIGIN = (
    "Assembled from verified figures and authorized passages by fixed templates; figures as the "
    "engine saved them (USD million, percentages to one decimal)."
)
QUOTED = "Explanation sentences are the engine's authorized claims, quoted as saved."


def _figure_rows(a: ans.DirectAnswer) -> str:
    signed = a.kind == "reconciliation"
    rows = []
    for i, f in enumerate(a.rows + ([a.total] if a.total else [])):
        ends = signed and i in (0, len(a.rows) - 1)
        value = ans.usd_m(f.value, signed=signed and not ends) if f.unit == "USD" else f.value
        cls = ' class="s3-total"' if f is a.total or ends else ""
        check = f'<div class="s3-muted">{esc(f.verification)}</div>' if f.verification else ""
        rows.append(
            f"<tr{cls}><td>{esc(f.label)}{check}</td><td class='s3-num s3-mono'>{esc(value)}</td>"
            f"<td>{link(f.source, 'iXBRL') if f.source else 'Source not saved'}</td></tr>"
        )
    return (
        f'<div class="s3-muted" style="margin-top:6px">{esc(a.table_title)}</div>'
        '<table class="s3-table"><thead><tr><th>Line item</th><th class="s3-num">USD million'
        f"</th><th>Source</th></tr></thead><tbody>{''.join(rows)}</tbody></table>"
    )


def _explanations(run: RunView, a: ans.DirectAnswer) -> str:
    if a.explanations:
        items = "".join(
            f"<li>{esc((e.get('claim') or {}).get('claim'))} "
            + " ".join(link(run.link_for(s.get("id")), "[source]") for s in e.get("sources") or [])
            + "</li>"
            for e in a.explanations
        )
        return (
            "<p><b>Management's explanation</b> <span class='s3-muted'>(authorized passages "
            f"only; quotes in Evidence assessment below)</span></p><ul style='margin:2px 0 0 18px'>"
            f"{items}</ul>"
        )
    if a.explanation_note:
        return f"<p><b>Management's explanation:</b> {esc(a.explanation_note)}</p>"
    return ""


def render_answer(run: RunView, q: dict) -> None:
    a = ans.build(q, run.fiscal, run.company, load_record(run.folder, q["question_id"]))
    label, tone, _ = p.status_label(a.status)
    body = "".join(f"<p>{esc(x)}</p>" for x in a.lead)
    if a.rows or a.total:
        body += _figure_rows(a)
    body += "".join(f'<p class="s3-muted">{esc(n)}</p>' for n in a.notes)
    body += _explanations(run, a)
    if a.unverified:
        body += (
            '<p style="margin-top:6px"><b>Rows the engine could not verify</b> '
            '<span class="s3-muted">(names as recorded; no values were saved)</span></p>'
            '<ul style="margin:2px 0 0 18px">'
            + "".join(f"<li>{esc(x)}</li>" for x in a.unverified)
            + "</ul>"
        )
    if a.missing:
        items = "".join(f"<li><b>{esc(m.requirement)}</b> {esc(m.text)}</li>" for m in a.missing)
        body += f'<div class="s3-missing"><b>Missing or not confirmed</b><ul>{items}</ul></div>'
    origin = ORIGIN + (" " + QUOTED if a.explanations else "")
    html_block(
        f'<div class="s3-answer {esc(a.tone)}"><div class="s3-answer-head">'
        f"{layer('Direct answer', 'data')}{badge(label, tone)}</div>{body}"
        f'<p class="s3-muted" style="margin-top:6px">{esc(origin)}</p></div>'
    )
