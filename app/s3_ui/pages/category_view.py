"""Four-category view of one question (see ../categories.py; nothing is decided here)."""

from __future__ import annotations

from collections.abc import Callable

from .. import categories as cat
from ..shell import esc, html_block, link


def _cell(c: cat.Cell) -> str:
    text = link(c.url, c.text) if c.url and c.text else esc(c.text)
    return text + (f'<div class="s3-muted">{esc(c.note)}</div>' if c.note else "")


def _table(t: cat.Table) -> str:
    def row(cells: list, tag: str, cls: str = "") -> str:
        num = [' class="s3-num"' if i in t.right else "" for i in range(len(cells))]
        inner = "".join(f"<{tag}{n}>{c}</{tag}>" for n, c in zip(num, cells, strict=True))
        return f"<tr{cls}>{inner}</tr>"

    last = len(t.rows) - 1
    body = "".join(
        row([_cell(c) for c in r], "td", ' class="s3-total"' if t.total and i == last else "")
        for i, r in enumerate(t.rows)
    )
    head = row([esc(h) for h in t.head], "th")
    return (
        f'<div class="s3-scroll"><table class="s3-table"><thead>{head}</thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def _items(items: list, passage: Callable[[str], str]) -> str:
    out = []
    for x in items:
        if isinstance(x, cat.Text):
            lead = f"<b>{esc(x.lead)}</b> " if x.lead else ""
            cls = ' class="s3-muted"' if x.muted else ""
            out.append(f"<p{cls}>{lead}{esc(x.text)}</p>")
        elif isinstance(x, cat.Table):
            out.append(_table(x))
        elif isinstance(x, cat.Quote):
            section = f" Section: {esc(x.section)}." if x.section else ""
            check = "" if x.verbatim else " The quote was not confirmed word for word."
            source = link(x.url, "Original filing") if x.url else "Source not saved"
            out.append(
                f'<div class="s3-quote">{esc(x.text)}</div>{passage(x.evidence_id)}'
                f'<p class="s3-muted">{source}.{section}{check} '
                f'<span class="s3-mono">{esc(x.evidence_id)}</span></p>'
            )
        elif isinstance(x, cat.More):
            out.append(
                f'<details class="s3-passage"><summary>{esc(x.title)}</summary>'
                f"{_items(x.items, passage)}</details>"
            )
    return "".join(out)


def render_categories(run, q: dict, passage: Callable[[str], str]) -> None:
    lines = "".join(
        f'<li><span class="s3-cat-tag {kind}">{esc(cat.CATEGORIES[kind][1])}</span>'
        f"<span>{esc(text)}</span></li>"
        for kind, text in cat.summary(q)
    )
    html_block(f'<div class="s3-answer"><ul class="s3-cat-summary">{lines}</ul></div>')
    for block in cat.document(run, q):
        number, _, title = cat.CATEGORIES[block.category]
        html_block(
            f'<section class="s3-cat {block.category}"><h3><b>{number}</b>{esc(title)}</h3>'
            f"{_items(block.items, passage)}</section>"
        )


def render_record(run, q: dict, passage: Callable[[str], str]) -> None:
    html_block(
        '<details class="s3-panel s3-cat-record"><summary>Technical record</summary>'
        f"{_items(cat.record(run, q), passage)}</details>"
    )


def outcome_badge(key: str) -> str:
    label, tone, icon = cat.OUTCOMES[key]
    return (
        f'<span class="s3-badge {tone}"><span class="s3-ico" aria-hidden="true">{icon}</span>'
        f"{esc(label)}</span>"
    )


def status_badges(q: dict) -> str:
    """The status of the question, then the two facts it comes from."""
    return (
        f'{outcome_badge(cat.outcome(q))} <span class="s3-muted">Numbers: '
        f"{esc(cat.numbers_badge(q)[0])} · Reason: {esc(cat.cause_badge(q)[0])}</span>"
    )
