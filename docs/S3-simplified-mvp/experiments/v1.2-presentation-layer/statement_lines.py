"""Printed lines of the primary statements of the four sample filings, kept with their links.  python statement_lines.py
Reads only the filings already saved on this computer. No network, no model call. The Layer 1 reader is used unchanged."""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; ROOT = HERE.parents[3]
sys.path[:0] = [str(EXP / "v1.2-statement-reader"), str(ROOT / "scripts"), str(ROOT / "src")]
RUNS = {"CF": EXP / "v1.2-e2e-paired/runs/primary/F-forced-CF", "DVN": EXP / "v1.2-e2e-paired/runs/primary/F-forced-DVN",
        "RTX": EXP / "v1.2-e2e-paired/runs/primary/F-forced-RTX", "SHW": EXP / "bc61-final-e2e/live-SHW"}


def printed(row):
    """Every printed amount of a row, left to right, signed as printed (parentheses = negative)."""
    out = []
    for c in row["cells"][1:]:
        y = re.sub(r"[$,\s\xa0]", "", c)
        if re.fullmatch(r"\(?\d+(?:\.\d+)?\)?", y): out.append(D(y.strip("()")) * (-1 if y.startswith("(") else 1))
        elif y in {"—", "–", "-"}: out.append(D(0))
    return out


def one(t):
    from statement_reader import Reader
    r = Reader((RUNS[t] / f"{t}.html").read_text(encoding="utf-8-sig")); out = {"ends": r.ends, "tables": {k: s["tables"] for k, s in r.statements.items()}, "statements": {}}
    for kind, faces in r.face.items():
        if len(faces) != 1: continue
        out["statements"][kind] = [{"row": x["row"], "label": x["label"], "printed": [str(v) for v in printed(x)],
            "facts": [{"end": f["end"], "concept": f["concept"], "unit": f["unit"], "value": None if f["value"] is None else str(f["value"]), "scale": f["scale"], "cell": f["cell"], "anchor": f["anchor"], "own_company": f["cik"] == r.cik} for f in x["facts"]]}
            for x in faces[0] if x["facts"] or printed(x)]
    return t, out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: res = dict(ex.map(one, RUNS))
    json.dump(res, open(HERE / "statement-lines.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for t in (sys.argv[1:] or RUNS):
        for kind, rows in res[t]["statements"].items():
            print(f"\n## {t} {kind} {res[t]['ends']}")
            for x in rows: print(f"{x['row']:3} {x['label'][:62]:62} {x['printed']} {x['facts'][0]['concept'][:40] if x['facts'] else ''}")
