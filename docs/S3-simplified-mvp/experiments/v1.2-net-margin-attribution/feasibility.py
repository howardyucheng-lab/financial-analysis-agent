"""BC-88, facts for the plan. Reads saved files only: no model call, no network, nothing outside this folder is written.
  python feasibility.py   -> feasibility.json (about half a minute)"""
import hashlib, html, json, re, subprocess
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
HELD_OUT = re.compile(r"(?<![A-Za-z])(GOOGL|NCLH|CASY|CVX|DVA|FIX|FSLR|STLD|NEE)(?![A-Za-z])", re.I)   # never opened
MARGIN = re.compile(r"net (?:profit |income |earnings )?margin|net (?:income|earnings|profit)[^.]{0,60} as a (?:percent|percentage|%) of (?:total |consolidated )?(?:net )?(?:sales|revenues?)|return on (?:sales|revenues?)", re.I)
read = lambda p: json.loads(p.read_text(encoding="utf-8"))  # noqa: E731


def files(*patterns):
    out = subprocess.run(["git", "ls-files", "-o", "-c", "--", *patterns], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    return [ROOT / f for f in out if "REVIEW" not in f and "node_modules" not in f and ".venv" not in f]


def split(n0, n1, r0, r1):
    """Net margin change in points: (total, from net income, from revenue), and the same with the other order of the two steps."""
    total = n1 / r1 - n0 / r0
    parts = {"net_income": (n1 - n0) / r1, "revenue": n0 / r1 - n0 / r0}; other = {"net_income": (n1 - n0) / r0, "revenue": n1 / r1 - n1 / r0}
    assert abs(sum(parts.values()) - total) < D("1e-20") and abs(sum(other.values()) - total) < D("1e-20")
    show = lambda x: f"{x * 100:.2f}"  # noqa: E731
    return {"prior": show(n0 / r0), "current": show(n1 / r1), "change": show(total), "parts": {k: show(v) for k, v in parts.items()}, "other_order": {k: show(v) for k, v in other.items()}}


def saved_run(path):
    r = read(path); amounts = {}
    for m in r.get("financial_metrics", []):
        if m.get("unit") == "USD": amounts.setdefault("N" if "ncome" in m["label"] else "R", {})[m["period"]] = D(m["value"])
    (p, c), n, v = sorted(amounts["N"]), amounts["N"], amounts["R"]
    related = {q: sorted({s["id"][-5:] for s in read(path.with_name(f"{q}.json")).get("scope_authorization", []) if s["role"]}) for q in ("Q_REV_001", "Q_NET_001", "Q_OPI_001", "Q_OPM_001") if path.with_name(f"{q}.json").is_file()}
    return {"run": path.parent.relative_to(ROOT).as_posix(), "split": split(n[p], n[c], v[p], v[c]), "second_model_called": bool(r.get("sol")),
            "authorized_for_net_margin": [s["id"][-5:] for s in r.get("scope_authorization", []) if s["role"]], "authorized_in_related_questions": related}


def margin_passages(path):
    raw = path.read_bytes(); name = re.search(rb"dei:TradingSymbol[^>]*>(?:<[^>]+>)*([A-Z.]{1,6})", raw); name = name.group(1).decode() if name else path.parent.name
    if HELD_OUT.fullmatch(name): return name, None
    text = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", raw.decode("utf-8", "ignore")); text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    return name, [text[max(0, m.start() - 80):m.end() + 200] for m in MARGIN.finditer(text)]


def main():
    runs = [saved_run(p) for p in files("docs/**/Q_NPM_001.json", "app/demo-data/**/Q_NPM_001.json")]
    found, seen, skipped = {}, {}, 0
    for p in files("*.htm", "*.html"):
        if HELD_OUT.search(p.relative_to(ROOT).as_posix()): skipped += 1; continue
        if p.stat().st_size > 300_000: seen.setdefault(hashlib.sha256(p.read_bytes()).hexdigest(), p)
    with ProcessPoolExecutor(6) as ex:
        for p, (name, hits) in zip(seen.values(), ex.map(margin_passages, seen.values(), chunksize=2)): found[p.relative_to(ROOT).as_posix()] = {"company": name, "passages": hits}
    out = {"saved_net_margin_runs": runs, "filings_searched": len(found), "companies": sorted({v["company"] for v in found.values()}), "skipped_held_out_paths": skipped, "filings_with_a_match": {k: v for k, v in found.items() if v["passages"]}}
    (HERE / "feasibility.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return out


if __name__ == "__main__":
    o = main(); print("runs", len(o["saved_net_margin_runs"]), "| filings", o["filings_searched"], "| companies", len(o["companies"]), "| skipped", o["skipped_held_out_paths"])
    print("authorized for net margin:", [(r["run"][-40:], r["authorized_for_net_margin"]) for r in o["saved_net_margin_runs"] if r["authorized_for_net_margin"]])
    for k, v in o["filings_with_a_match"].items(): print("==", v["company"], len(v["passages"]), k[-60:]); [print("    ", x) for x in v["passages"][:4]]
