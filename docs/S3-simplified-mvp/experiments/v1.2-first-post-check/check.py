"""Which statements of the first LinkedIn post still hold for the latest local version? Offline: saved filings and saved answers, no network, no model call.
  python check.py facts MDLZ     the frozen expected figures of one company against the engine with S3_STATEMENT_FALLBACK=on (one company per process: memory)
  python check.py answers        the two Verizon questions and Sherwin-Williams revenue, saved answers decided by the current rules (S3_SECOND_REVIEW=on)
  python check.py total          adds up -> results.json"""
import json, os, sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent; EXP = HERE.parent; sys.path[:0] = [str(EXP / "v1.2-bc69-revenue-amount"), str(EXP / "v1.2-scope-review-validation")]
RUNS = {"MDLZ": "bc62-mdlz-e2e-attempt2", "ORCL": "bc61-final-e2e", "UNP": "bc61-final-e2e", "SHW": "bc61-final-e2e", "VZ": "bc61-final-e2e"}  # the folders used by scoring-framework/score_mvp_final.py
SIX = ("revenue", "operating_income", "net_income", "operating_cash_flow", "current_assets", "current_liabilities")
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
def write(p, x): p.write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def facts(t):
    import impact
    golden = {**read(EXP / "three-company-golden-preflight/golden-provisional.json")["cases"], **read(EXP / "held-out-shw-vz/golden-provisional.json")["cases"]}[t]["facts"]
    got = impact.run((t, t, EXP / RUNS[t] / f"live-{t}"), False, True, []); want = [x for x in golden if x.get("metric") in SIX and "usd" in x]; found = [got["facts"].get(f"{x['metric']}|{x['end']}") for x in want]
    out = {"expected": len(want), "right": sum(v is not None and Decimal(v) == Decimal(x["usd"]) for v, x in zip(found, want)), "missing": sum(v is None for v in found), "questions": got["questions"]}; out["wrong"] = out["expected"] - out["right"] - out["missing"]; write(HERE / f"facts-{t}.json", out); print(t, out)


def answers():
    os.environ["S3_SECOND_REVIEW"] = "on"; import run_check as P
    def rules(name, answer=None):
        f, q, _ = P.filing_of(name); r = P.record(name); r = {**r, "sol": {"parsed": answer}} if answer else r
        return {i[-5:]: [f"{x['role']}: {x['reason']}" for x in v] for i, v in f.decide(q, r).items()}
    out = {n: rules(n) for n in ("VZ-revenue", "VZ-net-income")}; at = {i: c["id"][-5:] for i, c in enumerate(P.record("SHW-revenue")["candidates"], 1)}
    for k in (1, 2):  # saved paid answers of 2026-12-28; the extra field "scope" is shown, but the engine does not have it
        a = read(EXP / f"v1.2-scope-review-validation/runs/SHW-revenue-{k}.json")["answer"]; plain = {**a, "claims": [{x: y for x, y in c.items() if x != "scope"} for c in a["claims"]]}
        out[f"SHW-revenue answer {k}"] = {"model": {at[c["index"]]: f"{c['support']}, {c['scope']}" for c in a["claims"]}, "rules": rules("SHW-revenue", plain)}
    write(HERE / "answers.json", out); print(json.dumps(out, ensure_ascii=False, indent=1))


def total():
    c = {t: read(HERE / f"facts-{t}.json") for t in RUNS}; out = {"switches": {"S3_STATEMENT_FALLBACK": "on", "S3_SECOND_REVIEW": "on (answers only)"}, "figures": {k: sum(x[k] for x in c.values()) for k in ("expected", "right", "missing", "wrong")}, "companies": c, "answers": read(HERE / "answers.json")}
    write(HERE / "results.json", out); [(HERE / f"facts-{t}.json").unlink() for t in RUNS]; (HERE / "answers.json").unlink(); print(out["figures"])


if __name__ == "__main__": facts(sys.argv[2]) if sys.argv[1] == "facts" else {"answers": answers, "total": total}[sys.argv[1]]()
