"""Acceptance A7: does the fallback change which explanations are authorized?  python authorization_replay.py
Every saved question record with saved model outputs is run through the engine's own authorization twice: with the income-statement basis
the engine reads alone, and with the basis it reads when the fallback is on. No model call, no network."""
import json, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "v1.2-parser-investigation"))
import common as C, replay_settings as RS
RS.SETTINGS = {"S0": ((0, 0, 0), False)}


def basis(run_dir, settings, on):
    from bs4 import BeautifulSoup
    from s3_accounting_basis import income_statement_basis
    from s3_components import statement_fallback as F, verified_rows as V
    page = run_dir / f"{settings['ticker']}.html"; soup = BeautifulSoup(page.read_bytes(), "html.parser"); ends = [settings["prior"], settings["current"]]
    if not on: return income_statement_basis(soup, settings["cik"], ends, V), {}
    with F.active(V, page, SimpleNamespace(**settings)) as record: return income_statement_basis(soup, settings["cik"], ends, V), record["used"]


def folder(job):
    RS.SETTINGS = {"S0": ((0, 0, 0), False)}; C.engine(); run_dir = Path(job[0]); s = json.loads((run_dir / "settings.json").read_text(encoding="utf-8")); arms = {}
    for on in (False, True):
        b, used = basis(run_dir, s, on)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp); company = json.loads((run_dir / "structured.json").read_text(encoding="utf-8")); company["income_statement_basis"] = b
            (t / "structured.json").write_text(json.dumps(company), encoding="utf-8")
            for n in ["settings.json", f"{s['ticker']}.html"] + sorted({f"{q}.json" for _, q, _ in job[1]}):
                if (run_dir / n).is_file(): shutil.copyfile(run_dir / n, t / n)
            arms[on] = (RS.folder((str(t), job[1])), b["status"], used)
    return [{"record": a["record"], "ticker": a["ticker"], "qid": a["qid"], "source": a["source"], "basis": [arms[False][1], arms[True][1]], "fallback_used": sorted(arms[True][2]), "error": a["S0_error"],
             "saved_reproduced": a["S0"] == a["saved"], "off": a["S0"], "on": b["S0"], "same": a["S0"] == b["S0"] and a["S0_error"] == b["S0_error"]} for a, b in zip(arms[False][0], arms[True][0])]


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex: rows = [r for x in ex.map(folder, RS.tasks()) for r in x]
    allowed = lambda k: sum(bool(x[1]) for r in rows for x in r[k]); paired = [r for r in rows if "/F-forced-" in r["record"] or "/A-forced-" in r["record"] or "/part1/" in r["record"]]
    out = {"records": len(rows), "of_which_CF_DVN_RTX_forced_or_replacement_runs": len(paired), "saved_decisions_reproduced_without_fallback": sum(r["saved_reproduced"] for r in rows), "decisions_changed_by_fallback": sum(not r["same"] for r in rows),
           "authorized_passages": {"off": allowed("off"), "on": allowed("on")}, "records_where_the_fallback_was_used": sum("income" in r["fallback_used"] for r in rows), "net_income_records_with_changed_basis": sum(r["basis"][0] != r["basis"][1] and r["qid"] in ("Q_NET_001", "Q_NPM_001") for r in rows),
           "changed": [r for r in rows if not r["same"]], "not_reproduced": sorted({(r["record"]) for r in rows if not r["saved_reproduced"]})}
    (HERE / "authorization-replay.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print(json.dumps(out, indent=1)[:2500])
