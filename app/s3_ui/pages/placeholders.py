"""Review Center and Reports: placeholders until milestone M2.

M2 adds question decisions, the approval gate, the audit trail and downloads."""

from __future__ import annotations

from ..shell import Context, esc, html_block, layer, page_title


def _planned(ctx: Context, items: list[str]) -> None:
    rows = "".join(f"<li>{esc(i)}</li>" for i in items)
    html_block(
        f'<div class="s3-panel">{layer("Planned for milestone M2", "neutral")}'
        f"<p>This page is not implemented yet. Nothing here records a decision.</p>"
        f'<ul style="margin:0 0 0 18px">{rows}</ul></div>'
    )


def review(ctx: Context) -> None:
    page_title("Review Center", "Human decisions on each question and on the report.")
    _planned(
        ctx,
        [
            "Question decisions: Approve / Reject / Further Investigation Required, with notes",
            "Report Approval Gate with its conditions and confirmation statement",
            "Audit Trail: append-only events with a hash chain",
        ],
    )


def reports(ctx: Context) -> None:
    page_title("Reports", "AI analysis and human approval, side by side, and the downloads.")
    _planned(
        ctx,
        [
            "Downloads: Markdown (marked UNREVIEWED until decided), AI JSON, review package",
            "Analysis history, with Held-out results listed by runtime version",
        ],
    )
