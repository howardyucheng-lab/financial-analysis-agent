"""Manual section-path annotation for the counterfactual replay (no API calls; the engine and parser are not modified).

The annotator's judgments are encoded per filing as a format -> heading-level map, derived by reading the saved
10-K HTML (outline-{T}.txt plus raw markup). This is NOT a general parser: each map applies to one filing only.
Passage ids are assigned exactly as the engine's paragraphs() does, so every id matches the saved records.

Frozen rules (PLAN section 3):
  * levels come from markup only (bold / italic / underline / case), never from passage content or the question;
  * repeated page headers and "Table of Contents" links are not headings;
  * a heading whose <div> also holds the following table is still a heading (the engine skips such nodes);
  * where markup cannot establish the hierarchy, passages are marked ambiguous and keep their original path.

Only passages inside Item 7 are annotated; every other passage keeps its original path (recorded as unchanged).
Output: manual-paths.json  (frozen in FREEZE.json before counterfactual.py is run)

  python annotate.py
"""
import glob, hashlib, json, re, runpy, sys
from pathlib import Path
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = HERE.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
G = runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))["main"].__globals__
PRIMARY = EXP / "v1.2-e2e-paired/runs/primary"
ITEM7 = "Item 7. MD&A"


def fmt(node):
    """Formatting of the visible text runs that carry the heading (spans before any table)."""
    runs = []
    for s in node.find_all(["span", "b", "strong", "i", "em"]):
        if s.find_parent("table") or not s.get_text(strip=True):
            continue
        st = s.get("style", "")
        runs.append({
            "bold": s.name in {"b", "strong"} or bool(re.search(r"font-weight:\s*(?:bold|[7-9]00)\b", st, re.I)),
            "italic": s.name in {"i", "em"} or bool(re.search(r"font-style:\s*italic", st, re.I)),
            "underline": bool(re.search(r"text-decoration:\s*underline", st, re.I)),
        })
    if not runs:
        return None
    return {k: all(r[k] for r in runs) for k in ("bold", "italic", "underline")}


def leading_text(node):
    """Text of a node before its first table (a heading may share a <div> with the table it introduces)."""
    parts = []
    for child in node.children:
        if getattr(child, "name", None) == "table" or (getattr(child, "find", None) and child.find("table")):
            break
        parts.append(child.get_text() if hasattr(child, "get_text") else str(child))
    return " ".join(" ".join(parts).split())


# ---------------------------------------------------------------- per-filing judgments (manual)
def level_CF(text, f):
    # Page header repeated on every page; bullet list at the top of Item 7 is the MD&A index, not headings.
    if text == "CF INDUSTRIES HOLDINGS, INC." or text.startswith("•"):
        return None
    if f["bold"] and not f["italic"]:
        return 2          # Overview of CF Holdings, Consolidated Results of Operations, Liquidity and Capital Resources ...
    if f["bold"] and f["italic"]:
        return 3          # Our Company, Ammonia Segment, Cash Flows ...
    if f["italic"]:
        return 4          # Net Sales, Interest Expense ...
    return None


def level_DVN(text, f):
    if f["bold"] and not f["italic"]:
        return 2          # Executive Overview, Capital Resources, Uses and Liquidity ...
    if f["bold"] and f["italic"]:
        return 3          # Sources and Uses of Cash, Liquidity, Core Earnings ...
    if f["italic"]:
        return 4          # Operating Cash Flow, Capital Expenditures ...
    return None


# DVN: "Results of Operations" and the following "Production Volumes" ... "Income Taxes" have identical markup
# (bold italic 10pt) and Item 7 has no index. Markup alone would nest all of them under "Business and Industry
# Outlook". The hierarchy cannot be established from format, so these passages are ambiguous (rule 4).
DVN_AMBIGUOUS = ("Results of Operations", "Capital Resources, Uses and Liquidity")  # from first heading to next bold


def level_RTX(text, f):
    if f["bold"] and not f["italic"] and text.isupper():
        return 2          # SEGMENT REVIEW, LIQUIDITY AND FINANCIAL CONDITION ...
    if f["bold"] and not f["italic"]:
        return 3          # Collins Aerospace, Pratt & Whitney, Raytheon, Corporate and Eliminations and other ...
    if f["bold"] and f["italic"] and f["underline"]:
        return 3          # Industry Considerations, Cash Flow - Operating Activities ...
    if f["italic"]:
        return 4          # 2025 Compared with 2024 (bold italic or italic), 2025 Compared with 2024 Operating Activities
    return None


LEVEL = {"CF": level_CF, "DVN": level_DVN, "RTX": level_RTX}


def heading(node, text, t):
    if not text or len(text) > 150 or re.fullmatch(r"\d+|Table of Contents", text, re.I):
        return None
    if node.find_parent("a") or node.find("a", href=True):
        return None
    if text.endswith((".", ";", ":")) or len(text.split()) > 12:
        return None
    f = fmt(node)
    if not f or not (f["bold"] or f["italic"]):
        return None
    return LEVEL[t](text, f)


def annotate(t):
    run = PRIMARY / f"F-forced-{t}"
    company = json.loads((run / "structured.json").read_text(encoding="utf-8"))
    html = (run / f"{t}.html").read_text(encoding="utf-8-sig")
    docs = G["paragraphs"](html, company["filing"])
    tree = BeautifulSoup(html, "html.parser")
    out, n, path, in7, ambiguous = {}, 0, {}, False, False
    headings_seen = []
    for node in tree.find_all(["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]):
        if node.find_parent(["table", "ix:header", "ix:hidden", "script", "style"]):
            continue
        holds_table = node.find("table") is not None
        blocks_outside_tables = [b for b in node.find_all(["p", "div"]) if not b.find_parent("table")
                                 or not node in b.find_parent("table").parents]
        if node.find(["p", "div", "table"]) and not (holds_table and not blocks_outside_tables):
            continue
        text = " ".join(node.get_text().split())
        engine_heading = None if holds_table else G["section_heading"](node, text)
        if engine_heading and engine_heading[0] == 1:
            in7 = engine_heading[1] == ITEM7
            path = {1: engine_heading[1]}
            ambiguous = False
        elif in7:
            label = leading_text(node) if holds_table else text
            lv = heading(node, label, t) if label else None
            if lv:
                if t == "DVN" and lv == 2 and label not in DVN_AMBIGUOUS:
                    ambiguous = False
                if t == "DVN" and label == "Results of Operations":
                    ambiguous = True
                if t == "DVN" and label == "Capital Resources, Uses and Liquidity":
                    ambiguous = False
                path = {k: v for k, v in path.items() if k < lv}
                path[lv] = label
                headings_seen.append({"level": lv, "label": label, "in_table_div": holds_table})
        if holds_table or node.name not in {"p", "div"}:
            continue
        k = len(G["wrap"](text, 1800, break_on_hyphens=False)) if len(text.split()) >= 7 else 0
        for i in range(k):
            d = docs[n + i]
            if in7 and d["section_path"][:1] == [ITEM7]:
                manual = [path[x] for x in sorted(path)]
                out[d["id"]] = {"original": d["section_path"], "manual": d["section_path"] if ambiguous else manual,
                                "status": "ambiguous" if ambiguous else ("changed" if manual != d["section_path"] else "same")}
            else:
                out[d["id"]] = {"original": d["section_path"], "manual": d["section_path"], "status": "outside_item7"}
        n += k
    assert n == len(docs), (t, n, len(docs))
    return out, headings_seen


def main():
    result = {}
    for t in ("CF", "DVN", "RTX"):
        paths, heads = annotate(t)
        cands = set()
        for f in glob.glob(str(PRIMARY / f"*-forced-{t}" / "Q_*.json")):
            cands |= {c["id"] for c in json.loads(Path(f).read_text(encoding="utf-8"))["candidates"]}
        result[t] = {"headings": heads, "passages": paths, "candidates": sorted(cands)}
        st = {}
        for i in cands:
            st[paths[i]["status"]] = st.get(paths[i]["status"], 0) + 1
        print(t, "headings", len(heads), "| candidates by status", st)
    (HERE / "manual-paths.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print("sha256", hashlib.sha256((HERE / "manual-paths.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
