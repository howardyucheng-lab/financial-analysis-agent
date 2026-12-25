"""Formatting outline of a sealed filing's Item 7 for blind annotation. Uses markup only, never the candidate parser.
15 passages per company are sampled with a fixed seed; the outline shows headings plus the sampled passage ids."""
import json, random, re, sys
from concurrent.futures import ProcessPoolExecutor
import common as C

SEED = "parser-sealed-1"


def sig(spans):
    st = [s.get("style", "") for s in spans]
    al = lambda rx: st and all(re.search(rx, x, re.I) or ("weight" in rx and s.name in {"b", "strong"}) or ("italic" in rx and s.name in {"i", "em"}) for s, x in zip(spans, st))
    size = re.search(r"font-size:\s*([\d.]+)", st[0]) if st else None
    return ("B" if al(r"font-weight:\s*(?:bold|[7-9]00)") else "") + ("I" if al(r"font-style:\s*italic") else "") + \
           ("U" if al(r"text-decoration:[^;]*underline") else "") + (size.group(1) if size else "?")


def one(t):
    from bs4 import BeautifulSoup
    G = C.engine(); raw = C.html(t, True); docs = G["paragraphs"](raw, C.FILING); tree = BeautifulSoup(raw, "html.parser")
    ids, k, events = [d["text"] for d in docs], 0, []
    from textwrap import wrap
    for n in tree.find_all(["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]):
        if n.find_parent(["table", "ix:header", "ix:hidden", "script", "style"]): continue
        leaf = not n.find(["p", "div", "table"])
        if not leaf and not (n.find("table") and all(x.find_parent("table") for x in n.find_all(["p", "div"]))): continue
        spans = [s for s in n.find_all(["span", "b", "strong", "i", "em"]) if s.get_text(strip=True) and not s.find(["span", "b", "strong", "i", "em"]) and (leaf or not s.find_parent("table"))]
        text = " ".join((n.get_text() if leaf else " ".join(s.get_text() for s in spans)).split())
        if not text: continue
        f = sig(spans); link = bool(n.find("a", href=True))
        if len(text) <= 160 and ("B" in f or "I" in f or "U" in f or text.isupper() or re.match(r"item\s*(7|8)", text, re.I)) and not link:
            al = re.search(r"text-align:\s*(\w+)", n.get("style", "")); ind = re.search(r"(?:padding-left|text-indent|margin-left):\s*([\d.]+)", n.get("style", ""))
            events.append(["H", f"{f}{' T' if not leaf else ''}{' '+al.group(1) if al and al.group(1)!='justify' else ''}{' in'+ind.group(1) if ind else ''}", text])
        if leaf and n.name in {"p", "div"} and len(text.split()) >= 7:
            for part in wrap(text, 1800, break_on_hyphens=False):
                assert ids[k] == part; k += 1
                events.append(["P", k, part[:60]])
    start = max(i for i, e in enumerate(events) if e[0] == "H" and re.match(r"item\s*7\b(?!a)", e[2], re.I)) if any(
        e[0] == "H" and re.match(r"item\s*7\b(?!a)", e[2], re.I) for e in events) else None
    if start is None: return t, None, []
    end = next((i for i, e in enumerate(events) if i > start and e[0] == "H" and re.match(r"item\s*(7a|8)\b", e[2], re.I)), len(events))
    part = events[start:end]; ps = [e[1] for e in part if e[0] == "P"]
    pick = set(random.Random(SEED + t).sample(ps, min(15, len(ps))))
    lines = [f"[{e[1]}] {e[2]}" if e[0] == "H" else f"    >>> p{e[1]:04d}" for e in part if e[0] == "H" or e[1] in pick]
    return t, len(ps), lines


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        for t, n, lines in ex.map(one, sys.argv[1:] or C.GROUPS["sealed"]):
            (C.HERE / f"outline-{t}.txt").write_text(f"{t}: {n} passages in Item 7\n" + "\n".join(lines), encoding="utf-8"); print(t, n, len(lines))
