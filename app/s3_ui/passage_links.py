"""Links that open a cited passage inside the 10-K (UI layer only).

Format: `<filing url>#<nearest preceding element id>:~:text=<opening words>`. Browsers that
support text
fragments scroll to and highlight the passage; others fall back to the element id. The opening
words start at
8 and grow by 4 (up to 24) until they occur exactly once in the saved filing. If they never become
unique, the
link is the plain filing URL: the position is not guessed.

The engine, question bank, evidence authorization and runtime fingerprint are not involved.
"""

from __future__ import annotations

import html
import re
from urllib.parse import quote

TRANS = str.maketrans(
    {chr(0xA0): " ", chr(0x2019): "'", chr(0x2018): "'", chr(0x201C): '"', chr(0x201D): '"'}
)
BLOCK = re.compile(r"</?(div|p|tr|td|br|li|h\d)\b", re.I)


def filing_index(raw: str) -> tuple[str, list[tuple[int, str]]]:
    """Whitespace-normalised filing text plus (position, element id) pairs."""
    out: list[str] = []
    ids: list[tuple[int, str]] = []
    last_space = True
    for match in re.finditer(r"<[^>]+>|[^<]+", raw):
        token = match.group(0)
        if token.startswith("<"):
            found = re.search(r'\sid="([^"]+)"', token)
            if found:
                ids.append((len(out), found.group(1)))
            if BLOCK.match(token) and not last_space:
                out.append(" ")
                last_space = True
            continue
        for ch in html.unescape(token).translate(TRANS):
            if ch.isspace():
                if not last_space:
                    out.append(" ")
                last_space = True
            else:
                out.append(ch)
                last_space = False
    return "".join(out), ids


def locate(index: tuple[str, list[tuple[int, str]]], passage: str | None) -> dict:
    """Shortest unique opening prefix and nearest element id, or {'located': False}."""
    text, ids = index
    words = re.sub(r"\s+", " ", (passage or "").translate(TRANS)).strip().split(" ")
    if not words or words == [""]:
        return {"located": False}
    for n in range(8, min(len(words), 24) + 1, 4):
        prefix = " ".join(words[:n])
        if text.count(prefix) == 1:
            pos = text.index(prefix)
            anchor = next((i for p, i in reversed(ids) if p <= pos), "")
            return {"located": True, "prefix": prefix, "anchor": anchor}
    return {"located": False}


def build_url(filing_url: str, located: dict) -> str:
    if not located.get("located"):
        return filing_url
    fragment = quote(located["prefix"], safe="").replace("-", "%2D")
    return f"{filing_url}#{located.get('anchor', '')}:~:text={fragment}"


def passage_links(report: dict, filing_html: str) -> dict[str, dict]:
    """One entry per evidence card id in the report: located flag, prefix, anchor and URL."""
    filing_url = report["filing"]["source_url"]
    index = filing_index(filing_html)
    links: dict[str, dict] = {}
    for question in report.get("questions") or []:
        for card in question.get("evidence_cards") or []:
            if not card.get("id") or card["id"] in links:
                continue
            spans = card.get("spans") or []
            found = locate(index, spans[0] if spans else None)
            links[card["id"]] = {**found, "url": build_url(filing_url, found)}
    return links
