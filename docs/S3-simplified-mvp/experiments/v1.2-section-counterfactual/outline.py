"""Annotation aid (no API calls): list, in document order, every short formatted node in Item 7 together with
the passage ids the engine's parser assigns, their current section_path, and whether a passage is a Top 15
candidate in the 42 primary records. Output: outline-{T}.txt (read by the annotator; not used by the replay).

  python outline.py
"""
import glob, json, re, runpy, sys
from pathlib import Path
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = HERE.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
G = runpy.run_path(str(ROOT / "scripts/run_s3_mvp.py"))["main"].__globals__
PRIMARY = EXP / "v1.2-e2e-paired/runs/primary"


def candidate_ids(t):
    ids = set()
    for f in glob.glob(str(PRIMARY / f"*-forced-{t}" / "Q_*.json")):
        ids |= {c["id"] for c in json.loads(Path(f).read_text(encoding="utf-8"))["candidates"]}
    return ids


def style_of(node):
    tags = {s.name for s in node.find_all(["b", "strong", "i", "em"])}
    st = " ".join(s.get("style", "") for s in [node, *node.find_all("span")])
    out = []
    if tags & {"b", "strong"} or re.search(r"font-weight:\s*(?:bold|[7-9]00)", st, re.I): out.append("BOLD")
    if tags & {"i", "em"} or re.search(r"font-style:\s*italic", st, re.I): out.append("ITALIC")
    if re.search(r"text-decoration:\s*underline", st, re.I): out.append("UNDERLINE")
    m = re.search(r"font-size:\s*([\d.]+pt)", st)
    if m: out.append(m.group(1))
    m = re.search(r"(?:margin|padding|text-indent)-?left?:\s*([\d.]+pt)", st)
    if m: out.append("indent=" + m.group(1))
    return ",".join(out)


def main():
    for t in ("CF", "DVN", "RTX"):
        run = PRIMARY / f"F-forced-{t}"
        company = json.loads((run / "structured.json").read_text(encoding="utf-8"))
        html = (run / f"{t}.html").read_text(encoding="utf-8-sig")
        docs = G["paragraphs"](html, company["filing"])
        cands = candidate_ids(t)
        tree = BeautifulSoup(html, "html.parser")
        lines, n, in7 = [], 0, False
        for node in tree.find_all(["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]):
            if node.find_parent(["table", "ix:header", "ix:hidden", "script", "style"]) or node.find(["p", "div", "table"]):
                continue
            text = " ".join(node.get_text().split())
            ids = []
            if node.name in {"p", "div"} and len(text.split()) >= 7:
                k = len(G["wrap"](text, 1800, break_on_hyphens=False))
                ids = [docs[n + i]["id"] for i in range(k)]
                n += k
            if docs and ids and docs[n - 1]["section_path"][:1] == ["Item 7. MD&A"]:
                in7 = True
            elif ids and in7 and docs[n - 1]["section_path"][:1] != ["Item 7. MD&A"]:
                in7 = False
            heading = G["section_heading"](node, text)
            if not in7 and not (heading and heading[1] == "Item 7. MD&A"):
                continue
            short = text and len(text) <= 150 and not ids
            if heading or short:
                lines.append(f"  H{heading[0] if heading else '-'} [{style_of(node)}] {text[:110]}")
            for i in ids:
                mark = "*" if i in cands else " "
                lines.append(f"{mark} {i[-5:]} {' > '.join(docs[n - 1]['section_path'][1:])} | {text[:70]}")
                break
        (HERE / f"outline-{t}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(t, len(lines), "lines;", len(cands), "candidates;",
              sum(1 for d in docs if d["id"] in cands and d["section_path"][:1] == ["Item 7. MD&A"]), "candidates in Item 7")


if __name__ == "__main__":
    main()
