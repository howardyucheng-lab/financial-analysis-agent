"""Step 1: read-only survey of heading problems (dev, regression and survey groups only)."""
import collections, json, re, sys
from concurrent.futures import ProcessPoolExecutor
import common as C


def one(t):
    G = C.engine(); from bs4 import BeautifulSoup
    raw = C.html(t); docs = G["paragraphs"](raw, C.FILING); tree = BeautifulSoup(raw, "html.parser")
    item7 = [d for d in docs if d["section_path"] and re.search(r"item 7\b(?!a)|md&a", d["section_path"][0], re.I)]
    seen = collections.Counter(); skipped = []; items = []
    for n in tree.find_all(["p", "div", "h1", "h2", "h3", "h4", "h5", "h6"]):
        if n.find_parent(["table", "ix:header", "ix:hidden", "script", "style"]):
            continue
        if n.find(["p", "div", "table"]):
            if n.find("table") and not n.find(["p", "div"], recursive=False):
                # leaf-like node that mixes inline text with a table
                for s in n.find_all("span"):
                    if not s.find_parent("table") and not s.find("table") and not s.find("span"):
                        x = " ".join(s.get_text().split())
                        if x and re.search(r"font-weight:\s*(?:bold|[7-9]00)\b", s.get("style", ""), re.I): skipped.append(x)
            continue
        x = " ".join(n.get_text().split()); h = G["section_heading"](n, x)
        if h: seen[h] += 1
        if re.match(r"^item\s*7\b", x, re.I) and len(x) < 160: items.append((x[:90], h[0] if h else None))
    lens = collections.Counter(len(d["section_path"]) for d in docs)
    return t, {"docs": len(docs), "item7_docs": len(item7), "item7_nodes": items[:5], "path_len": dict(sorted(lens.items())),
               "repeated": [(k[1][:60], k[0], v) for k, v in seen.most_common(6) if v >= 8],
               "bold_with_table": len(skipped), "bold_examples": skipped[:12],
               "item7_paths": collections.Counter(" > ".join(d["section_path"][1:]) for d in item7).most_common(4)}


if __name__ == "__main__":
    ts = C.GROUPS["dev"] + C.GROUPS["regression"] + C.GROUPS["survey"]
    with ProcessPoolExecutor(5) as ex: res = dict(ex.map(one, ts))
    (C.HERE / "survey.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for t, r in res.items():
        print("==", t, r["docs"], "i7", r["item7_docs"], r["item7_nodes"], "len", r["path_len"]); print("   rep", r["repeated"]); print("   tbl", r["bold_with_table"], r["bold_examples"]); print("   top", r["item7_paths"])
