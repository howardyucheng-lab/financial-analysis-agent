"""How often does a development filing name net margin? Free, local, about 10 seconds; the nine final held-out companies are refused by sr_common.
The control (gross or operating margin) shows that the text was read. Whether a hit explains why net margin changed was decided by reading, not here."""
import html, json, re, sys  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-statement-reader"))
import sr_common as S  # noqa: E402
OF_SALES = r"(?:percent(?:age)?|%) of (?:our |net |total |consolidated )*(?:sales|revenues?)"
NAME = re.compile(rf"\bnet (?:income |earnings |profit )?(?:\(loss\) )?margins?\b|\bnet (?:income|earnings|profit|loss)\b[^|.;]{{0,90}}{OF_SALES}|{OF_SALES}[^|.;]{{0,40}}\bnet (?:income|earnings|profit)\b", re.I)
CONTROL = re.compile(r"(?:gross|operating)(?: income| profit)? margins?|operating income as a percentage", re.I)


def one(case):
    text = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", S.case_html(case)); text = re.sub(r"(?i)</?(?:div|p|tr|table|td|li|h[1-6]|br)\b[^>]*>", " | ", text)
    text = re.sub(r"(?:\|\s*)+", "| ", " ".join(html.unescape(re.sub(r"<[^>]+>", "", text)).split()))
    return {"case": case[0], "company": case[1], "characters": len(text), "control": len(CONTROL.findall(text)), "names_net_margin": [text[max(0, m.start() - 80):m.end() + 200] for m in NAME.finditer(text)]}


if __name__ == "__main__":
    with ThreadPoolExecutor(6) as pool: rows = list(pool.map(one, S.cases()))
    named = sorted({r["company"] for r in rows if r["names_net_margin"]}); n = len({r["company"] for r in rows})
    out = {"filings": len(rows), "companies": n, "companies_that_name_net_margin": named, "upper_limit_95_if_none_explains_it": round(1 - 0.05 ** (1 / n), 3), "rows": rows}
    (HERE / "net-margin-scan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print({k: v for k, v in out.items() if k != "rows"})
    for r in rows:
        for hit in r["names_net_margin"]: print(r["case"], "|", hit)
