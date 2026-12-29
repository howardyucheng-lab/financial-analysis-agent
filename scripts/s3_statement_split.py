"""Split a verified total into the printed statement lines that add up to it.

Used only for "Calculated Financial Insights". A split is shown only if all of this holds, otherwise it is refused:
- the printed total equals the engine-verified amount in both years;
- the lines add up exactly in every printed year, and in only one way (signs come from arithmetic, never from labels);
- every amount used has its own inline tag in the same cell, for the right year, company, currency and scale, with the same amount.
The lines themselves (for example cost of goods sold) are not verified one by one by the engine.
"""
import re
from decimal import Decimal, InvalidOperation
from itertools import product

from bs4 import BeautifulSoup

from s3_components.statement_reader import Reader, _tables, text_of

AMOUNT = re.compile(r"\(?\d+(?:\.\d+)?\)?")
DASHES = {"—", "–", "-"}
REFUSALS = {
    "statement_not_identified": "the statement was not identified as a single consolidated table",
    "target_not_found": "the total was not found on the statement",
    "fewer_than_two_years": "the statement does not print two years of amounts",
    "lines_do_not_add_up": "no set of printed lines adds up exactly to the total",
    "several_splits_add_up": "more than one set of printed lines adds up to the total",
    "total_differs_from_verified_value": "the printed total differs from the verified amount",
    "line_differs_from_its_tag": "a printed line could not be matched with its own tagged amount",
    "contributions_do_not_add_up": "the contributions do not add up to the total change",
}


class Node:
    """One statement line that holds money amounts, with the lines that add up to it."""
    def __init__(self, row):
        self.row, self.vec, self.parts, self.ambiguous = row, [c["amount"] for c in row["cells"]], [], False


class Statements:
    """The consolidated statements of one filing: printed amounts, each with the tag found in the same cell."""
    def __init__(self, html):
        self.reader = Reader(html)
        self.rows = {}
        positions = {number: (start, end) for start, end, number in _tables(html)}
        for kind, found in self.reader.statements.items():
            if found["status"] == "unique":
                start, end = positions[found["tables"][0]]
                labels = {r["row"]: r["label"] for r in self.reader.face[kind][0]}
                self.rows[kind] = self._read(html[start:end], labels)

    def _read(self, raw, labels):
        out = []
        for number, tr in enumerate(BeautifulSoup(raw, "html.parser").find_all("tr"), 1):
            cells = []
            for cell in tr.find_all(["td", "th"], recursive=False)[1:]:
                shown = re.sub(r"[$,\s\xa0]", "", text_of(cell)).replace("−", "-")
                if shown in DASHES:
                    cells.append({"amount": Decimal(0), "tags": self._tags(cell)})
                elif AMOUNT.fullmatch(shown):
                    sign = -1 if shown.startswith("(") else 1
                    cells.append({"amount": Decimal(shown.strip("()")) * sign, "tags": self._tags(cell)})
            if cells:
                out.append({"row": number, "label": labels.get(number, ""), "cells": cells})
        return out

    def _tags(self, cell):
        tags = []
        for tag in cell.find_all("ix:nonfraction"):
            context = self.reader.ctx.get(tag.get("contextref")) or {}
            try:
                number = Decimal(text_of(tag).replace(",", "").replace(" ", ""))
                scale = int(tag.get("scale") or 0)
            except (InvalidOperation, ValueError):
                number, scale = None, None
            tags.append({"number": number, "scale": scale, "concept": tag.get("name", ""), "anchor": tag.get("id"),
                         "unit": self.reader.units.get(tag.get("unitref"), "?"), "end": context.get("end"),
                         "start": context.get("start"), "own": context.get("cik") == getattr(self.reader, "cik", None),
                         "whole_company": not context.get("dim", True)})
        return tags

    def find(self, kind, anchor=None, concept=None, values=None):
        """The row that holds a verified amount: by its link on the page, otherwise the only row with both amounts."""
        rows = self.rows.get(kind) or []
        if anchor:
            for row in rows:
                if any(t["anchor"] == anchor for c in row["cells"] for t in c["tags"]):
                    return row
        if concept and values:
            hits = [r for r in rows if all(any(
                t["number"] is not None and t["whole_company"] and t["end"] == end and t["concept"].split(":")[-1] == concept
                and t["number"].scaleb(t["scale"]) == abs(value) for c in r["cells"] for t in c["tags"])
                for end, value in values.items())]
            return hits[0] if len(hits) == 1 else None
        return None


def money_lines(rows):
    """Per-share amounts, share counts, the year header and all-zero lines are left out."""
    out = []
    for row in rows:
        node = Node(row)
        tags = [t for c in row["cells"] for t in c["tags"]]
        years = all(1990 < x < 2100 and x == int(x) for x in node.vec)
        if (years and not tags) or not any(node.vec) or any(t["unit"] != "USD" or not t["own"] for t in tags):
            continue
        out.append(node)
    columns = max((len(n.vec) for n in out), default=0)
    return [n for n in out if len(n.vec) == columns], columns


def _splits(stack, node, columns, free_signs=10):
    """Every way the lines directly above add up to this line in every printed year."""
    found = {}
    for size in range(2, len(stack) + 1):
        tail = stack[-size:]
        signs = [(1,) * size, (1,) + (-1,) * (size - 1)]
        if size <= free_signs:
            signs = [(1,) + rest for rest in product((1, -1), repeat=size - 1)]
        for choice in signs:
            parts = list(zip(choice, tail))
            if all(sum(s * p.vec[i] for s, p in parts) == node.vec[i] for i in range(columns)):
                found[tuple((s, id(p)) for s, p in parts)] = parts
    return list(found.values())


def _income_tree(rows, target):
    """Read from the top; each printed subtotal absorbs the lines that add up to it.
    Lines left over above the target mean that a subtotal in between did not add up: the split is coarser and says so."""
    nodes, columns = money_lines(rows)
    if columns < 2:
        return None, "fewer_than_two_years"
    stack = []
    for node in nodes:
        found = _splits(stack, node, columns)
        if len(found) == 1:
            node.parts = found[0]
            del stack[-len(found[0]):]
        elif found:
            node.ambiguous = True
        if node.row["row"] == target:
            if node.parts:
                return node, "stops_at_a_subtotal" if stack else "complete"
            return None, "several_splits_add_up" if node.ambiguous else "lines_do_not_add_up"
        stack.append(node)
    return None, "target_not_found"


def _flat_sum(rows, target):
    """Cash flow statement and balance sheet sections: all lines above, added as printed."""
    nodes, columns = money_lines(rows)
    at = next((i for i, n in enumerate(nodes) if n.row["row"] == target), None)
    if at is None or columns < 2:
        return None, "target_not_found" if at is None else "fewer_than_two_years"
    good = [k for k in range(2, at + 1)
            if all(sum(n.vec[i] for n in nodes[at - k:at]) == nodes[at].vec[i] for i in range(columns))]
    if len(good) != 1:
        return None, "several_splits_add_up" if good else "lines_do_not_add_up"
    nodes[at].parts = [(1, n) for n in nodes[at - good[0]:at]]
    return nodes[at], "complete"


def _leaves(node, stops, sign=1):
    """Signed lines. Stops at lines that have their own question, and at a subtotal formed directly from revenue."""
    out = []
    for s, part in node.parts:
        direct = (len(part.parts) == 2 and any(q.row["row"] in stops for _, q in part.parts)
                  and not any(q.parts for _, q in part.parts if q.row["row"] not in stops))
        if part.row["row"] in stops or not part.parts or direct:
            out.append((sign * s, part))
        else:
            out += _leaves(part, stops, sign * s)
    return out


def _own_tag(cell, end, scale):
    """The tag in this cell that carries the printed amount, or None."""
    return next((t for t in cell["tags"] if t["number"] is not None and t["end"] == end and t["scale"] == scale
                 and t["unit"] == "USD" and t["own"] and t["number"] == abs(cell["amount"])), None)


def split(statements, kind, row, verified, stop_rows=()):
    """(result, None) or (None, reason). `verified` = {period end: engine-verified USD amount}, current period first.

    result: lines [{label, sign, current, prior, anchor}] in the statement's unit, scale, and whether it stops at a subtotal."""
    rows = statements.rows.get(kind)
    if not rows:
        return None, "statement_not_identified"
    if row is None:
        return None, "target_not_found"
    node, how = _income_tree(rows, row["row"]) if kind == "income" else _flat_sum(rows, row["row"])
    if node is None:
        return None, how
    columns, scale = {}, None
    for end, value in verified.items():
        hit = [(i, t) for i, c in enumerate(node.row["cells"]) for t in c["tags"]
               if t["end"] == end and t["whole_company"] and t["number"] is not None and t["number"] == abs(c["amount"])
               and node.vec[i].scaleb(t["scale"]) == value]
        if len({(i, t["scale"]) for i, t in hit}) != 1 or (scale is not None and scale != hit[0][1]["scale"]):
            return None, "total_differs_from_verified_value"
        columns[end], scale = hit[0][0], hit[0][1]["scale"]
    current, prior = verified
    lines = []
    for sign, part in _leaves(node, stop_rows) if kind == "income" else node.parts:
        anchor = None
        for end in (prior, current):
            cell = part.row["cells"][columns[end]]
            tag = _own_tag(cell, end, scale)
            if tag is None and cell["amount"] != 0:
                return None, "line_differs_from_its_tag"
            anchor = (tag or {}).get("anchor") or anchor
        # a line with amounts only in an earlier year still links to its own row
        anchor = anchor or next((t["anchor"] for c in part.row["cells"] for t in c["tags"] if t["anchor"]), None)
        lines.append({"label": part.row["label"], "row": part.row["row"], "sign": sign, "anchor": anchor,
                      "current": part.vec[columns[current]], "prior": part.vec[columns[prior]]})
    for end, name in ((current, "current"), (prior, "prior")):
        if sum(x["sign"] * x[name] for x in lines).scaleb(scale) != verified[end]:
            return None, "contributions_do_not_add_up"
    return {"lines": lines, "scale": scale, "stops_at_a_subtotal": how == "stops_at_a_subtotal"}, None
