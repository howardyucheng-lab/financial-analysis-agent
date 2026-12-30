"""Reports: AI analysis next to human approval, downloads, report contents, analysis history."""

from __future__ import annotations

import hashlib
from collections import Counter

import streamlit as st

from .. import export, live_runner, run_store
from .. import presentation as p
from .. import review as rv
from ..shell import (
    LIVE,
    Context,
    _demo,
    _report_sha,
    _service,
    badge,
    empty_state,
    esc,
    html_block,
    layer,
    page_title,
    record_once,
    runner,
)
from .review import ai_status, decision_badge, need_reviewer


def _downloaded(svc: rv.ReviewService, kind: str, name: str, digest: str) -> None:
    svc.record(
        "report.downloaded",
        actor=svc.identity.display_name,
        kind=kind,
        file=name,
        sha256=digest,
        report_state=svc.report_status().state,
    )


def render(ctx: Context) -> None:
    page_title("Reports", "AI analysis and human approval, side by side, and the downloads.")
    if not ctx.run:
        empty_state(ctx)
        return
    if not ctx.service:
        need_reviewer()
        return
    svc, run = ctx.service, ctx.run
    record_once(ctx, "reports.viewed", "reports")
    status = svc.report_status()
    decisions = svc.decisions()
    left, right = st.columns(2)
    with left:
        counts = Counter(export.status_text(run, q) for q in run.questions)
        items = "".join(
            f"<tr><td>{esc(k)}</td><td class='s3-num'>{v}</td></tr>" for k, v in counts.items()
        )
        html_block(
            f'<div class="s3-panel">{layer("AI analysis", "ai")}'
            f"<p>{badge('Completed', 'ai')} {len(run.questions)} questions</p>"
            f'<table class="s3-table"><tbody>{items}</tbody></table></div>'
        )
    with right:
        kinds = Counter(rv.DECISIONS[d["decision"]] for d in decisions.values())
        items = "".join(
            f"<tr><td>{esc(k)}</td><td class='s3-num'>{v}</td></tr>" for k, v in kinds.items()
        )
        decided_by = (
            f"<p class='s3-muted'>By {esc(status.current['reviewer'])} (self-entered) at "
            f"{esc(status.current['created_at'][:19])} UTC</p>"
            if status.current
            else ""
        )
        html_block(
            f'<div class="s3-panel">{layer("Human approval", "human")}'
            f"<p>Report {badge(status.label, status.tone)} {len(decisions)}/{len(run.questions)} "
            f"questions decided</p>{decided_by}"
            f'<table class="s3-table"><tbody>{items or "<tr><td>No decisions yet</td></tr>"}'
            "</tbody></table></div>"
        )
    _downloads(ctx, svc)
    _contents(svc)
    _history(ctx)


def _downloads(ctx: Context, svc: rv.ReviewService) -> None:
    status = svc.report_status()
    html_block(layer("Downloads", "neutral"))
    if not status.decided:
        html_block(f'<div class="s3-warning-bar" role="note">{esc(export.UNREVIEWED_LINE)}</div>')
    c1, c2, c3 = st.columns(3)
    md_name, md = export.markdown_report(svc)
    js_name, js = export.ai_json(svc)
    with c1:
        st.download_button(
            "Report (Markdown)" + ("" if status.decided else " — UNREVIEWED"),
            md,
            file_name=md_name,
            mime="text/markdown",
            on_click=_downloaded,
            args=(svc, "markdown", md_name, hashlib.sha256(md).hexdigest()),
            use_container_width=True,
        )
        st.caption(md_name)
    with c2:
        st.download_button(
            "AI analysis (JSON, unchanged)",
            js,
            file_name=js_name,
            mime="application/json",
            on_click=_downloaded,
            args=(svc, "ai_json", js_name, hashlib.sha256(js).hexdigest()),
            use_container_width=True,
        )
        st.caption(js_name)
    with c3:
        if status.decided:
            pkg_name, pkg = export.review_package(svc, ctx.entry)
            st.download_button(
                "Review package (zip)",
                pkg,
                file_name=pkg_name,
                mime="application/zip",
                on_click=_downloaded,
                args=(svc, "review_package", pkg_name, hashlib.sha256(pkg).hexdigest()),
                use_container_width=True,
            )
            st.caption(pkg_name)
        else:
            st.button("Review package (zip)", disabled=True, use_container_width=True)
            st.caption("Available after a report decision in the Review Center.")


def _contents(svc: rv.ReviewService) -> None:
    decisions = svc.decisions()
    notes = svc.store.notes(svc.scope)
    rows = "".join(
        f"<tr><td class='s3-mono'>{esc(q['question_id'])}</td>"
        f"<td>{esc(p.question_title(q['question_id'], q.get('question')))}</td>"
        f"<td>{ai_status(svc.run, q)}</td>"
        f"<td>{decision_badge(decisions.get(q['question_id']))}</td>"
        f"<td>{esc((decisions.get(q['question_id']) or {}).get('reviewer', ''))}</td>"
        f"<td class='s3-num'>{sum(1 for n in notes if n['question_id'] == q['question_id'])}</td>"
        "</tr>"
        for q in svc.run.questions
    )
    html_block(
        f'<div class="s3-panel">{layer("Report contents", "neutral")}'
        '<table class="s3-table"><thead><tr><th>ID</th><th>Question</th><th>AI status</th>'
        '<th>Human decision</th><th>Reviewer</th><th class="s3-num">Notes</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>"
    )


def _history(ctx: Context) -> None:
    """The results of the current source, with this reviewer's report state. A result of an earlier
    version is listed only while it is open or if this reviewer has reviewed it."""
    rows = []
    opened = ctx.run.run_id if ctx.run else None
    if ctx.mode == LIVE:
        items = []
        listed = {r["run_id"] for r in runner().listed_runs(opened)}
        for status in runner().public_runs():
            entry = live_runner.live_entry(status)
            other = None
            if status["state"] == "succeeded":
                try:
                    folder = live_runner.run_folder(status["run_id"]) / "output"
                    other = run_store.load_run(folder, status["run_id"])
                except run_store.RunDataError:
                    other = None
            items.append((entry, other, live_runner.STATES[status["state"]][0]))
        source, note = (
            "live",
            (
                "Live runs of this Workbench (var/runs). Cached Demo results are listed in Cached "
                "Demo mode only; their reviews are kept apart."
            ),
        )
    else:
        items = []
        catalog = run_store.load_catalog()
        listed = {e["run_id"] for e in catalog if not e.get("archived")} | {opened}
        for entry in catalog:
            try:
                other = _demo(
                    entry["run_id"], str(run_store.DEMO_DIR), _report_sha(entry["run_id"])
                )
            except run_store.RunDataError:
                other = None
            items.append((entry, other, "Saved"))
        source, note = (
            "demo",
            (
                "Saved results of the version now online. Results of earlier versions are kept; "
                "they open by link and are listed here once you have reviewed them. Live runs are "
                "listed in Live mode."
            ),
        )
    for entry, other, state in items:
        svc = _service(other, ctx.runtime, ctx.user, source) if other else None
        review_state = svc.report_status() if svc else None
        if entry["run_id"] not in listed and (not review_state or review_state.state == "draft"):
            continue
        current = " (open)" if entry["run_id"] == opened else ""
        rows.append(
            f"<tr><td class='s3-mono'>{esc(entry['run_id'])}{esc(current)}</td>"
            f"<td>{esc(entry['ticker'])}</td><td class='s3-mono'>{esc(entry['runtime'][:8])}</td>"
            f"<td>{esc(p.role_label(entry.get('role')))}</td><td>{esc(state)}</td>"
            f"<td class='s3-num'>{len(other.questions) if other else '—'}</td>"
            f"<td>{badge(review_state.label, review_state.tone) if review_state else 'No report'}"
            "</td></tr>"
        )
    html_block(
        f'<div class="s3-panel">{layer("Analysis history", "neutral")}'
        f'<p class="s3-muted" style="margin:0 0 4px">{esc(note)} Report states are this '
        "reviewer's.</p>"
        '<table class="s3-table"><thead><tr><th>Run</th><th>Company</th><th>Runtime</th>'
        '<th>Role</th><th>Run state</th><th class="s3-num">Questions</th><th>Report</th></tr>'
        f"</thead><tbody>{''.join(rows)}</tbody></table></div>"
    )
