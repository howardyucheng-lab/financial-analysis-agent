"""Reports: AI analysis next to human approval, downloads, report contents, analysis history."""

from __future__ import annotations

import hashlib
from collections import Counter

import streamlit as st

from .. import export, run_store
from .. import presentation as p
from .. import review as rv
from ..shell import (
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
)
from .review import decision_badge


def _downloaded(svc: rv.ReviewService, kind: str, name: str, digest: str) -> None:
    svc.record(
        "report.downloaded",
        actor=st.session_state.get("reviewer"),
        kind=kind,
        file=name,
        sha256=digest,
        report_state=svc.report_status().state,
    )


def render(ctx: Context) -> None:
    page_title("Reports", "AI analysis and human approval, side by side, and the downloads.")
    if not ctx.run or not ctx.service:
        empty_state(ctx)
        return
    svc, run = ctx.service, ctx.run
    record_once(ctx, "reports.viewed", "reports")
    status = svc.report_status()
    decisions = svc.decisions()
    left, right = st.columns(2)
    with left:
        counts = Counter(p.status_label(q.get("display_status"))[0] for q in run.questions)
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
    notes = svc.store.notes(svc.run_id)
    rows = "".join(
        f"<tr><td class='s3-mono'>{esc(q['question_id'])}</td>"
        f"<td>{esc(p.question_title(q['question_id'], q.get('question')))}</td>"
        f"<td>{badge(*p.status_label(q.get('display_status'))[:2])}</td>"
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
    rows = []
    for entry in run_store.load_catalog():
        try:
            other = _demo(entry["run_id"], str(run_store.DEMO_DIR), _report_sha(entry["run_id"]))
        except run_store.RunDataError:
            continue
        status = _service(other, ctx.runtime).report_status()
        current = " (open)" if ctx.run and entry["run_id"] == ctx.run.run_id else ""
        rows.append(
            f"<tr><td class='s3-mono'>{esc(entry['run_id'])}{esc(current)}</td>"
            f"<td>{esc(entry['ticker'])}</td><td class='s3-mono'>{esc(entry['runtime'][:8])}</td>"
            f"<td>{esc(p.role_label(entry.get('role')))}</td><td>Cached Demo</td>"
            f"<td class='s3-num'>{len(other.questions)}</td>"
            f"<td>{badge(status.label, status.tone)}</td></tr>"
        )
    html_block(
        f'<div class="s3-panel">{layer("Analysis history", "neutral")}'
        '<p class="s3-muted" style="margin:0 0 4px">Every saved result is listed on its own, '
        "including both Held-out versions (official bb9bd377 and the re-run on 1c7a5f6b). Live "
        "runs are added in milestone M3.</p>"
        '<table class="s3-table"><thead><tr><th>Run</th><th>Company</th><th>Runtime</th>'
        '<th>Role</th><th>Source</th><th class="s3-num">Questions</th><th>Report</th></tr>'
        f"</thead><tbody>{''.join(rows)}</tbody></table></div>"
    )
