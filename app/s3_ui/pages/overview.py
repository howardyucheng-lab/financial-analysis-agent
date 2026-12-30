"""Overview: filing, result provenance, key figures, run status and screening signals."""

from __future__ import annotations

import streamlit as st

from .. import categories as cat
from .. import presentation as p
from .. import run_store
from ..shell import LIVE, Context, badge, empty_state, esc, html_block, layer, link, page_title
from . import live
from .category_view import outcome_badge


def render(ctx: Context) -> None:
    page_title(
        "Overview",
        "Filing, key figures and the screening signals that decided which questions to ask.",
    )
    if ctx.mode == LIVE:
        live.panel(ctx)
    if not ctx.run:
        if ctx.mode != LIVE:
            empty_state(ctx)
        return
    run, entry = ctx.run, ctx.entry or {}
    left, right = st.columns([1, 1])
    with left:
        _filing(run)
    with right:
        _provenance(entry)
    left, right = st.columns([1.35, 1])
    with left:
        _key_figures(run)
    with right:
        _run_status(run, entry, ctx)
    _signals(run)


def _filing(run: run_store.RunView) -> None:
    f, fiscal = run.filing, run.fiscal
    target, prior = fiscal.get("target") or {}, fiscal.get("prior") or {}
    rows = [
        ("Company", f"{esc(run.company)} ({esc(run.ticker)})"),
        ("Form / Accession", f'<span class="s3-mono">10-K · {esc(f.get("accession"))}</span>'),
        ("Filed", f'<span class="s3-mono">{esc(f.get("filing_date"))}</span>'),
        (
            "Target period",
            f'<span class="s3-mono">FY{esc(target.get("fiscal_year"))} · ended '
            f"{esc(target.get('period_end'))}</span>",
        ),
        (
            "Comparison period",
            f'<span class="s3-mono">FY{esc(prior.get("fiscal_year"))} · ended '
            f"{esc(prior.get('period_end'))}</span>",
        ),
        ("Source", link(f.get("source_url"), "Open 10-K on SEC")),
    ]
    body = "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in rows)
    html_block(
        f'<div class="s3-panel">{layer("Data · Filing", "data")}<dl class="s3-kv">{body}</dl></div>'
    )


def _provenance(entry: dict) -> None:
    lines = "".join(f"<p style='margin:0 0 6px'>{esc(x)}</p>" for x in p.provenance_lines(entry))
    role = p.role_label(entry.get("role"))
    tone = "warning" if p.is_held_out(entry.get("role")) else "neutral"
    live = str(entry.get("role") or "").startswith("live")
    source = "Live run · saved run folder" if live else "Cached Demo · read-only"
    html_block(
        f'<div class="s3-panel">{layer("Result provenance", "neutral")}'
        f'<p style="margin:0 0 8px">{badge(role, tone)} '
        f"{badge(source, 'neutral')}"
        f' <span class="s3-muted">Viewing makes no API calls.</span></p>'
        f'<div class="s3-muted">{lines}</div></div>'
    )


def _key_figures(run: run_store.RunView) -> None:
    target, prior = run.periods()
    rows = []
    computed = False
    for row in run_store.key_figures(run):
        change = "Not available"
        if row["change"] is not None:
            change = p.fmt(row["change"], row["change_kind"], signed=True)
            computed |= bool(row["change_note"])
        unit = p.unit_suffix(row["kind"])
        label = esc(row["label"]) + (
            f' <span class="s3-muted">({esc(unit)})</span>' if unit else ""
        )
        cells = []
        for period, key in (("prior", "previous"), ("target", "current")):
            shown = p.fmt(row[key], row["kind"])
            text = esc(shown)
            src = row["sources"].get(period)
            cells.append(f'<td class="s3-num s3-mono">{link(src, shown) if src else text}</td>')
        missing = (
            f'<div class="s3-muted">Missing: {esc(", ".join(row["missing"]))}</div>'
            if row["missing"]
            else ""
        )
        rows.append(
            f"<tr><th scope='row' style='font-weight:500;color:#242424'>{label}{missing}</th>"
            f"{''.join(cells)}<td class='s3-num s3-mono'>{esc(change)}</td></tr>"
        )
    note = (
        "Amounts in USD million. Amount changes are computed in the UI by dividing the two "
        "verified values; "
        "margin and ratio changes are the engine's screening values. Linked figures open the iXBRL "
        "fact."
    )
    html_block(
        f'<div class="s3-panel">{layer("Data · Key figures", "data")}<div class="s3-scroll">'
        '<table class="s3-table"><thead><tr><th>Metric</th>'
        f'<th class="s3-num">{esc(prior)}</th><th class="s3-num">{esc(target)}</th>'
        '<th class="s3-num">Change</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div><p class="s3-muted" style="margin:8px 0 '
        f'0">{esc(note)}</p>'
        "</div>"
    )


def _run_status(run: run_store.RunView, entry: dict, ctx: Context) -> None:
    if ctx.service:
        status = ctx.service.report_status()
        decided = len(ctx.service.decisions())
        review_line = (
            f"{decided}/{len(run.questions)} questions decided in the Review Center "
            f"({ctx.service.identity.label})"
        )
    else:
        from ..review import ReportStatus

        status = ReportStatus("draft", None, [])
        review_line = "Enter a reviewer name in the sidebar to open your review workspace"
    four = [cat.shown(run, q["question_id"]) for q in run.questions]
    if four and all(four):  # an explanation found and figures verified are counted apart
        found = [cat.outcome(q) for q in four]
        counts = [(outcome_badge(k), found.count(k)) for k in cat.OUTCOMES if k in found]
        note = f'<p class="s3-muted" style="margin:6px 0 0">{esc(cat.OUTCOME_NOTE)}</p>'
    else:
        saved = run_store.question_status_counts(run)
        counts, note = [(badge(*p.status_label(k)[:2]), n) for k, n in saved.items()], ""
    items = "".join(f"<tr><td>{b}</td><td class='s3-num'>{n}</td></tr>" for b, n in counts)
    summary = entry.get("summary") or {}
    seconds = f"{summary['seconds']} s · " if summary.get("seconds") is not None else ""
    cost = (
        f"{summary.get('calls')} model calls · USD {summary.get('usd'):.4f} · {seconds}"
        + ("Workbench ledger" if str(entry.get("role") or "").startswith("live") else "saved run")
        if summary.get("usd") is not None
        else "Not recorded"
    )
    completed = sum(1 for q in run.trace.get("questions") or [] if q.get("status") == "completed")
    total = len(run.trace.get("questions") or []) or len(run.questions)
    html_block(
        f'<div class="s3-panel">{layer("Run status", "neutral")}'
        '<table class="s3-table"><tbody>'
        f'<tr><td>AI analysis</td><td>{badge("Completed", "ai")} <span class="s3-muted">'
        f"{completed}/{total} questions completed</span></td></tr>"
        f"<tr><td>Human review</td><td>{esc(review_line)}</td></tr>"
        f"<tr><td>Report approval</td><td>{badge(status.label, status.tone)}</td></tr>"
        f'<tr><td>Cost of this run</td><td class="s3-mono">{esc(cost)}</td></tr>'
        "</tbody></table>"
        f'<div style="margin-top:8px">{layer("AI · Answer status by question", "ai")}'
        f'<table class="s3-table"><tbody>{items}</tbody></table>{note}</div></div>'
    )


def _signals(run: run_store.RunView) -> None:
    c = run.counts
    selected = {sid for q in run.questions for sid in q.get("signal_ids") or []}
    rows = []
    for name in run.signal_order:
        s = run.signals[name]
        label, tone = p.signal_status(s.get("status"))
        used = "Yes" if name in selected else "—"
        rows.append(
            f"<tr><td>{esc(p.signal_label(name))}<div class='s3-muted "
            f"s3-mono'>{esc(name)}</div></td>"
            f"<td>{esc(p.rule_text(s))}</td><td class='s3-mono'>{esc(p.observed_text(s))}</td>"
            f"<td>{badge(label, tone)}"
            + (
                f"<div class='s3-muted'>Missing: {esc(', '.join(s.get('missing') or []))}</div>"
                if s.get("status") == "unavailable"
                else ""
            )
            + f"</td><td>{used}</td></tr>"
        )
    summary = (
        f"{c.get('triggered', 0)} flagged for review · {c.get('not_triggered', 0)} not flagged "
        f"· {c.get('unavailable', 0)} not computable"
    )
    html_block(
        f'<div class="s3-panel">{layer("Data · Screening signals", "data")}'
        f'<p class="s3-muted" style="margin:0 0 6px">{esc(summary)}. A flagged signal selects '
        f"questions for "
        'review; it is not a confirmed financial risk.</p><div class="s3-scroll"><table '
        'class="s3-table">'
        "<thead><tr><th>Signal</th><th>Screening rule</th><th>Observed</th><th>Result</th>"
        "<th>Selects a question</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div></div>"
    )
