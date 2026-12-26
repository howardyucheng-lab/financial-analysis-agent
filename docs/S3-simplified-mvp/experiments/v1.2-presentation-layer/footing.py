"""Split a printed total into the printed lines above it. Signs come from arithmetic, never from label keywords:
a split is accepted only if it adds up exactly in every printed year and no other split does. Otherwise it is refused."""
from decimal import Decimal as D
from itertools import product


class Node:
    def __init__(self, row, vec): self.row, self.vec, self.parts, self.ambiguous = row, vec, [], False


def usable(rows):
    """Money lines only: per-share amounts, share counts, percentages, the year header and all-zero lines are left out."""
    out = []
    for r in rows:
        v = [D(x) for x in r["printed"]]
        if not v or all(1990 < x < 2100 and x == int(x) for x in v) or not any(v): continue
        if r["facts"] and not all(f["unit"] == "USD" and f["own_company"] for f in r["facts"]): continue
        out.append(Node(r, v))
    n = max((len(x.vec) for x in out), default=0)
    return [x for x in out if len(x.vec) == n], n


def differs_from_tag(node, ends):
    """The amount read from the page must equal the row's own tagged amount for the same period (signs are printed differently)."""
    return any(f["end"] == e and f["value"] is not None and abs(D(f["value"])) != abs(node.vec[i]) * D(10) ** f["scale"] for i, e in enumerate(ends) if i < len(node.vec) for f in node.row["facts"])


def total(parts, i): return sum(s * p.vec[i] for s, p in parts)


def splits(stack, node, n, signs=10):
    """Every way the lines directly above add up to this line."""
    found = {}
    for k in range(2, len(stack) + 1):
        tail = stack[-k:]; tries = [(1,) * k, (1,) + (-1,) * (k - 1)]
        if k <= signs: tries = [(1,) + p for p in product((1, -1), repeat=k - 1)]
        for t in tries:
            parts = list(zip(t, tail))
            if all(total(parts, i) == node.vec[i] for i in range(n)): found[tuple((s, id(p)) for s, p in parts)] = parts
    return list(found.values())


def income_tree(rows, target_row):
    """Read the income statement from the top; each printed subtotal absorbs the lines that add up to it.
    Lines left over above the target mean that a subtotal in between did not add up: the split is then coarser and must say so."""
    nodes, n = usable(rows); stack = []
    if n < 2: return None, "fewer_than_two_years"
    for node in nodes:
        s = splits(stack, node, n)
        if len(s) == 1: node.parts = s[0]; del stack[-len(s[0]):]
        elif s: node.ambiguous = True
        if node.row["row"] == target_row:
            return (node, "ok" if not stack else "stops_at_a_subtotal") if node.parts else (None, "several_splits_add_up" if node.ambiguous else "lines_do_not_add_up")
        stack.append(node)
    return None, "target_not_found"


def flat_sum(rows, target_row):
    """Cash flow and balance sheet sections: all lines above, added as printed."""
    nodes, n = usable(rows); at = next((i for i, x in enumerate(nodes) if x.row["row"] == target_row), None)
    if at is None: return None, "target_not_found"
    good = [k for k in range(2, at + 1) if all(sum(x.vec[i] for x in nodes[at - k:at]) == nodes[at].vec[i] for i in range(n))]
    if len(good) != 1: return None, "several_splits_add_up" if good else "lines_do_not_add_up"
    nodes[at].parts = [(1, x) for x in nodes[at - good[0]:at]]; return nodes[at], "ok"


def lines(node, stop_rows=(), sign=1):
    """Leaf lines with their sign. Stops at rows that have their own question, and at a subtotal formed directly from revenue."""
    out = []
    for s, p in node.parts:
        keep = p.row["row"] in stop_rows or not p.parts or (len(p.parts) == 2 and any(q.row["row"] in stop_rows for _, q in p.parts) and not any(q.parts for _, q in p.parts if q.row["row"] not in stop_rows))
        out += [(sign * s, p)] if keep else lines(p, stop_rows, sign * s)
    return out
