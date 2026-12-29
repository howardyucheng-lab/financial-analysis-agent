"""No network, no model call. The engine's own first half (statements, cover dates, figures, signals, question selection) runs on every saved filing
with the corrections of BC-66, BC-95 and BC-96. The run records whether a correction had any effect. Where it had one, or where the run stopped, the
version before the corrections runs too and every difference is listed. Without an effect both versions take the same way through the same code; this
is checked by running both versions in full on five companies (BIIB, CF, DVN, ED, GIS).
  git archive 844f2d0 scripts src | tar -x -C <old tree>
  python replay.py run <tree> <on|off> TICKER         -> replayed/<old|new>-<on|off>-TICKER.json   (on/off: S3_STATEMENT_FALLBACK)
  python replay.py tickers                            -> the list, one process per ticker is enough
  python replay.py compare                            -> replay.json
The nine final held-out companies are refused by sr_common."""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[3]
OUT = HERE / "replayed"  # not committed: reproducible
PREPARED = EXP / "v1.2-three-company-test/prepared"
KEYS = ("ticker", "accession", "stem", "filed", "current", "prior", "cik", "fy", "prior_fy")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cases():
    sys.path.insert(0, str(EXP / "v1.2-statement-reader"))
    import sr_common as C
    new = [(f"{p.name}-2025", p.name, p) for p in sorted(PREPARED.iterdir()) if (p / f"{p.name}.json").is_file()]
    assert not {t for _, t, _ in new} & set(C.REFUSED)
    return [c for c in C.cases() if c[2]] + new


def labels(engine, folder, ticker, s):
    """Both covers are read again with this version. A cover that is not saved is taken from the saved record, or (Hilton only) assumed, and marked."""
    saved = read(folder / "fiscal-metadata.json") if (folder / "fiscal-metadata.json").is_file() else {}
    got, how = {}, {}
    for key, end, name in (("target", s["current"], f"{ticker}.html"), ("prior", s["prior"], f"{ticker}-prior-10k.html")):
        if (folder / name).is_file():
            try:
                got[key], how[key] = engine.cover((folder / name).read_bytes(), "saved"), "read"
            except ValueError as error:
                got[key], how[key] = None, f"not read: {error}"
        elif saved.get(key, {}).get("status") == "verified":
            got[key], how[key] = {**saved[key]}, "saved record"
            got[key].pop("verified_period_starts", None)
        elif ticker == "HLT" and got.get("target"):
            got[key], how[key] = {"fiscal_year": got["target"]["fiscal_year"] - 1, "period_end": end, "status": "verified"}, "ASSUMED, not saved"
        else:
            got[key], how[key] = None, "not saved"
    return got, how


def one(engine, case):
    cid, t, folder = case
    s = read(folder / "settings.json")
    result = {}
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        out = Path(tmp)
        for ext in ("html", "json"):
            shutil.copyfile(folder / f"{t}.{ext}", out / f"{t}.{ext}")
        args = SimpleNamespace(**{k: s.get(k) for k in KEYS}, questions=None, concept_mappings=None, output=out)
        got, result["labels"] = labels(engine, folder, t, s)
        resolve = engine.resolve
        engine.resolve = lambda *_: resolve(got["target"], got["prior"], args.current, args.prior)
        effect = result["effect"] = [k for k, v in got.items() if v and re.fullmatch(r"\d+/\d+/\d+", v.get("source_fields", {}).get("DocumentPeriodEndDate", ""))]
        original = getattr(engine, "statement_revenue", None)
        if original:
            def recorded(*a):
                before = (list(a[4]), list(a[5]))
                after = original(*a)
                if (after[0], after[1]) != before:
                    effect.append("revenue of the income statement")
                return after
            engine.statement_revenue = recorded
        ctx = SimpleNamespace(args=args, out=out)
        try:
            engine.company_validation(ctx)
            engine.company_screening(ctx)
        except Exception as error:
            return cid, {**result, "stopped": f"{type(error).__name__}: {str(error)[:200]}"}
        finally:
            engine.resolve = resolve
            if original:
                engine.statement_revenue = original
        company = read(out / "structured.json")
        facts = {f"{x['name']}|{x['period_end']}": [str(x["value"]), x["concept"], x["source_url"].rsplit("#", 1)[-1]] for x in company.pop("validated_facts")}
        selection = engine.build_s3_question_selection(ctx.screening, read(engine.QUESTION_BANK))
        return cid, {**result, "facts": facts, "questions": [q["question_id"] for q in selection["questions"]],
                     "signals": {x["name"]: x["status"] for x in ctx.screening["signals"]},
                     "screening": json.loads(json.dumps(ctx.screening, default=str)), "diagnostics": read(out / "concept-diagnostics.json"), "rest": company}


def run(tree, fallback, only):
    every = [c for c in cases() if not only or c[1] in only]
    tree = Path(tree).resolve()
    sys.path[:0] = [str(tree / "scripts"), str(tree / "src")]
    os.environ.update(S3_STATEMENT_FALLBACK=fallback, SEC_USER_AGENT="offline replay", OPENAI_API_KEY="disabled")
    import run_s3_mvp as engine

    def blocked(*a, **k):
        raise OSError("no network in this replay")
    import urllib.request
    engine.urlopen = urllib.request.urlopen = engine.OpenAI = engine.ChatOpenAI = blocked
    if hasattr(engine, "sec_download"):
        engine.sec_download.PAUSES = ()
    assert Path(engine.__file__).is_relative_to(tree) and Path(engine.structured.__file__).is_relative_to(tree)
    import financial_analysis_agent as F
    assert Path(F.__file__).is_relative_to(tree), F.__file__
    result = {}
    for case in every:
        start = time.perf_counter()
        key, value = one(engine, case)
        result[key] = value
        print(key, value.get("stopped") or f"{len(value['facts'])} figures, {len(value['questions'])} questions", round(time.perf_counter() - start), "s", flush=True)
    return result


def compare():
    report = {}
    for fallback in ("on", "off"):
        old, new = ({k: v for f in sorted(OUT.glob(f"{version}-{fallback}-*.json")) for k, v in read(f).items()} for version in ("old", "new"))
        for row in (*old.values(), *new.values()):
            row["effect"] = row.get("effect")
        needed = [k for k, v in new.items() if v["effect"] or "stopped" in v]
        assert set(new) == {c[0] for c in cases()} and set(needed) <= set(old), "some filings were not replayed"
        both = len(old)
        for key, row in old.items():
            row["effect"] = new[key]["effect"]
        old = {k: old.get(k, v) for k, v in new.items()}  # no effect recorded: the same result
        for key in old:
            a, b = old[key], new[key]
            if a == b:
                continue
            row = {"labels": [a["labels"], b["labels"]] if a["labels"] != b["labels"] else "same", "stopped": [a.get("stopped"), b.get("stopped")]}
            if "facts" in b:
                before = a.get("facts", {})
                row.update(new_figures={k: v for k, v in b["facts"].items() if k not in before}, changed_or_lost_figures=[k for k, v in before.items() if b["facts"].get(k) != v],
                           questions=[a.get("questions"), b["questions"]], signals_not_computable=[sum(v == "unavailable" for v in x.get("signals", {}).values()) for x in (a, b)],
                           other_company_data_same=a.get("rest") == b["rest"], new_notes=[d for d in b["diagnostics"] if d not in a.get("diagnostics", [])])
            report[f"{key} | fallback {fallback}"] = row
        print("fallback", fallback, "|", len(old), "filings | same result:", sum(old[k] == new[k] for k in old), "| both versions run in full on", both, "| stopped before", sum("stopped" in v for v in old.values()), "after", sum("stopped" in v for v in new.values()))
        report[f"summary | fallback {fallback}"] = {"filings": len(old), "both_versions_run_in_full": both, "same_result": sum(old[k] == new[k] for k in old), "stopped_before": {k: v["stopped"] for k, v in old.items() if "stopped" in v}, "stopped_after": {k: v["stopped"] for k, v in new.items() if "stopped" in v}}
    (HERE / "replay.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report, indent=1, ensure_ascii=False)[:9000])


def main():
    OUT.mkdir(exist_ok=True)
    if sys.argv[1] == "compare":
        return compare()
    if sys.argv[1] == "tickers":
        return print("\n".join(sorted({t for _, t, _ in cases()})))
    tree, fallback, ticker = sys.argv[2:]
    name = f"{'new' if Path(tree).resolve() == ROOT else 'old'}-{fallback}-{ticker}.json"
    result = run(tree, fallback, [ticker])
    (OUT / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
