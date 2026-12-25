"""Candidate parser changes P1-P3 and the paired authorization rule A1. Experiment only: the engine is not modified.

P1  drop running page headers/footers: the same heading text at the page edge on many pages (no company names used)
P2  accept ':', '-' and dashes, not only '.', after 'Item <number>'
P3  read headings that share a node with a table (text outside the table only); paths change, paragraphs never do
A1  let a passage inherit a company-level MD&A heading from an ancestor, unless a local scope lies in between
With every flag off, paths() equals the engine's paragraphs(); check_equal.py verifies it on every filing.
"""
import collections, copy, re
from textwrap import wrap
from bs4 import BeautifulSoup, NavigableString, Tag
import common as C

G = C.engine()["main"].__globals__
BLOCKS = ["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]
SKIP = ["table", "ix:header", "ix:hidden", "script", "style"]
EDGE, MIN_PAGES, MIN_SHARE = 3, 5, 0.8
ITEM = re.compile(r"^Item\s+\d+[A-Z]?\s*[.:\-\u2013\u2014]", re.I)
ITEM7 = re.compile(r"^Item\s+7\s*[.:\-\u2013\u2014]\s*Management.s Discussion and Analysis", re.I)
clean = lambda x: " ".join(x.split())


def heading(node, text, p2):
    h = G["section_heading"](node, text)
    if not p2 or (h and h[0] == 1) or not ITEM.match(text or ""):
        return h
    # Same markup test as the engine: reuse it on a neutral label, then apply the wider punctuation.
    probe = copy.copy(node)
    probe.clear()
    for child in node.children:
        probe.append(copy.copy(child))
    spans = [s for s in probe.find_all(["span", "b", "strong"]) if s.get_text(strip=True)]
    bold = spans and all(s.name in {"b", "strong"} or re.search(r"font-weight:\s*(?:bold|[7-9]00)\b", s.get("style", ""), re.I) for s in spans)
    if len(text) > 150 or not bold or node.find_parent("a") or node.find("a", href=True):
        return h
    return (1, "Item 7. MD&A") if ITEM7.match(text) else (1, text)


def running_headers(tree):
    """ids() of nodes that carry a running header or footer, found from page breaks and repetition only."""
    order, pages = [], [[]]
    for n in tree.find_all(True):
        if n.name == "hr" or re.search(r"page-break-(?:after|before)\s*:\s*(?:always|page)", n.get("style", ""), re.I):
            if pages[-1]:
                pages.append([])
            if n.name == "hr":
                continue
        if n.name in BLOCKS and not n.find(["p", "div", "table"]) and not n.find_parent(SKIP):
            text = clean(n.get_text())
            if text:
                pages[-1].append((n, text))
                order.append(text)
    edge = collections.defaultdict(list)
    for page in pages:
        zone = page if len(page) <= 2 * EDGE else page[:EDGE] + page[-EDGE:]
        for n, text in zone:
            edge[text].append(n)
    total = collections.Counter(order)
    return {id(n) for text, nodes in edge.items() if len(nodes) >= MIN_PAGES and len(nodes) / total[text] >= MIN_SHARE for n in nodes}


def table_runs(node, tree):
    """Inline text runs that sit directly beside a table in the same node, as stand-alone nodes in reading order."""
    if any(not x.find_parent("table") for x in node.find_all(["p", "div"])):
        return []
    runs, now = [], []
    for child in node.children:
        cut = isinstance(child, Tag) and (child.name in {"table", "br"} or child.find("table"))
        if cut:
            runs.append(now)
            now = []
        else:
            now.append(child)
    runs.append(now)
    out = []
    for run in runs:
        box = tree.new_tag("div")
        for child in run:
            box.append(NavigableString(str(child)) if isinstance(child, NavigableString) else copy.copy(child))
        # Text outside any span is not bold, so the engine's markup test would not see it.
        if clean(box.get_text()) and not any(isinstance(c, NavigableString) and c.strip() for c in box.children):
            out.append(box)
    return out


def paths(html, filing, p1=False, p2=False, p3=False):
    """The engine's paragraphs() with the flagged changes. Adds scope_trail: every heading since the last Item."""
    tree = BeautifulSoup(html, "html.parser")
    out, headings, trail = [], {}, []
    toc = G["toc_heading_paths"](tree)
    depth = None
    drop = running_headers(tree) if p1 else set()

    def take(shown, where, text):
        nonlocal headings, depth, trail
        found = heading(shown, text, p2)
        if not found:
            return
        level, label = found
        toc_path = G["indexed_heading_path"](where, text, toc)
        if level == 1:
            headings, depth, trail = {1: label}, None, []
        elif toc_path and 1 in headings:
            headings = {1: headings[1]}
            for index, part in enumerate(toc_path, 2):
                headings[index] = part
            depth = max(headings)
        else:
            if depth is not None and level == 3 and G["italic_heading"](shown):
                level = depth + 1
            else:
                depth = None
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = label
        trail = trail + [label]

    for node in tree.find_all(BLOCKS):
        if node.find_parent(SKIP):
            continue
        if node.find(["p", "div", "table"]):
            if p3 and node.find("table"):
                for box in table_runs(node, tree):
                    take(box, node, clean(box.get_text()))
            continue
        text = clean(node.get_text())
        if id(node) not in drop:
            take(node, node, text)
        if node.name not in {"p", "div"}:
            continue
        for part in wrap(text, 1800, break_on_hyphens=False) if len(text.split()) >= 7 else []:
            out.append({"id": f"{filing['accession']}-live-p{len(out)+1:04d}", "text": part, **filing,
                        "section_path": list(headings.values()), "scope_trail": trail})
    return out


# ------------------------------------------------------------------ A1
ORIGINAL_ROLE = G["authorization_role"]
S = __import__("s3_scope")
RUN_IN = re.compile(r"^[A-Z\u2022\u00b7][^.;:\u2013\u2014]{1,60}\s[\u2013\u2014]\s")
canon = lambda x: " " + re.sub(r"\band\b ?", "", S.normalize(x)).strip() + " "


def scope_names(html, members):
    """Names of the filing's own reportable segments (iXBRL members): {segment: spellings to look for}.
    The first word alone counts only when the filing never writes it in lower case, so it is a proper noun."""
    text = clean(BeautifulSoup(html, "html.parser").get_text(" "))
    lower = set(re.findall(r"\b[a-z]{3,}\b", text))
    names = {}
    for m in members:
        base = re.sub(r" segment$", "", m)
        spell = {canon(base)}
        if len(base.split()) > 1 and len(base.split()[0]) > 3 and base.split()[0] not in lower:
            spell.add(canon(base.split()[0]))
        names.setdefault(base, set()).update(spell)
    return names


def named(text, names):
    x = canon(text)
    return {k for k, spell in names.items() if any(s in x for s in spell)}


CAUSE = re.compile(r"\b(?:due to|driven by|attribut\w+ to|result(?:ed|ing)? (?:from|of)|because|relat\w+ to|offset by|reflect\w*)\b", re.I)


def segment_subject(text, names):
    """True when a sentence is about one segment: exactly one is named before the sentence gives its cause."""
    return any(len(named(CAUSE.split(x, maxsplit=1)[0], names)) == 1 for x in re.split(r"(?<=[.!?;])\s+", text))


def several_registrants(html):
    """A combined filing (several registrants on the cover): a heading does not say which company it covers."""
    found = re.findall(r'<ix:nonNumeric[^>]*name="dei:EntityRegistrantName"[^>]*>(.*?)</ix:nonNumeric>', html, re.I | re.S)
    return len({S.normalize(BeautifulSoup(x, "html.parser").get_text(" ")) for x in found}) > 1


def candidate_role(source, span, target, definitions, *, names, target_year=None, combined=False, **kw):
    """A1. (a) Inherit a company-level MD&A heading from an ancestor when nothing local lies in between.
    (b) A company-level heading never covers a sentence whose subject is one reportable segment (BC-75). Naming a
    segment as a cause, or several as a breakdown, is how filings explain a company-wide change.
    (c) In a combined filing a company-level heading alone proves nothing."""
    role, reason = ORIGINAL_ROLE(source, span, target, definitions, **kw)
    text = source.get("text") or span["quote"]
    if role and reason == "company_level_section":
        if combined:
            return None, "several_registrants"
        return (None, "segment_subject") if segment_subject(span["quote"], names) else (role, reason)
    if role or reason != "unconfirmed_financial_scope" or target != "consolidated" or combined:
        return role, reason
    path, trail = source.get("section_path") or [], source.get("scope_trail") or []
    if len(path) < 3 or not re.search(r"\bitem 7\b|\bmd a\b", S.normalize(path[0])):
        return role, reason
    above = [h for h in path[1:-1] if S.COMPANY_LEVEL_HEADING.fullmatch(S.normalize(h))]
    if not above or above[-1] not in trail:
        return role, reason
    since = trail[len(trail) - 1 - trail[::-1].index(above[-1]) + 1:]
    normal = " " + S.normalize(text) + " "
    other_year = lambda x: (ys := re.findall(r"\b20\d\d\b", x)) and str(target_year) not in ys
    blocked = (any(S.LOCAL_SCOPE_TERM.search(h) or named(h, names) or S.normalize(h) in definitions for h in since)
               or other_year(path[-1]) or other_year(text)
               # The whole passage is checked, so a short quote cannot hide a local scope named beside it.
               or S.LOCAL_SCOPE_TERM.search(text) or S.REGIONAL_REVENUE.search(text)
               or any(" " + d + " " in normal for d in definitions) or segment_subject(text, names)
               or RUN_IN.match(text)                                                 # its own label sets the scope
               or span["quote"].rstrip().endswith(":") or text.rstrip().endswith(":"))  # a lead-in gives no cause (BC-80)
    return (role, reason) if blocked else (span["support"], "company_level_ancestor")
