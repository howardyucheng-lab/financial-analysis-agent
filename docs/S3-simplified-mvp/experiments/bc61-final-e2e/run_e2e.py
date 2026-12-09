"""BC-61 five-company one-click E2E on the candidate runtime 1c7a5f6b (bb9bd377 + accounting-basis veto).

MDLZ, UNP, ORCL are development; SHW keeps its held-out Golden; VZ is a REGRESSION case here (its held-out result
is the bb9bd377 run in final-e2e and is kept unchanged). Hard cap for all five runs together: USD 0.30.

Runs only after the project developer approves the freeze: candidate-fingerprint.json must carry a freeze block.
SEC inputs are pinned saved files; SHW/VZ also require the approved, hash-checked held-out Golden.
"""

import argparse
import hashlib
import io
import json
import os
import sqlite3
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PEP = HERE.parent / "pep-one-click-candidate-acceptance"
sys.path.insert(0, str(PEP))
from run import (ROOT, EX, ROUND_CAP, TOTAL_CAP, LEDGER, BudgetStop, IntegrationStop, Ledger,
                 app, gated_send, httpx2, load_dotenv, one_click, read, save, sha)
import run_s3_graph

FROZEN = HERE
HELD = EX / "held-out-shw-vz"
import importlib.util
_spec = importlib.util.spec_from_file_location("bc56_run", EX / "three-company-bc56-e2e/run_e2e.py")
bc56_run = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(bc56_run)
PRE = EX / "three-company-golden-preflight"
MDLZ = EX / "mdlz-holdout-e2e/sources"
UOP = EX / "unp-orcl-offline-preflight"
TITLES = {"MDLZ": "Mondelez International, Inc.", "UNP": "Union Pacific Corp", "ORCL": "Oracle Corp",
          "SHW": "SHERWIN WILLIAMS CO", "VZ": "VERIZON COMMUNICATIONS INC"}
EXPECTED = "1c7a5f6be6079e48338696a3a4f75e8f9cdd97b005e5b63ea43c85f06b58db92"
REGRESSION = EX / "bc61-accounting-basis/regression.xml"


def held_out_approved():
    approval = read(HELD / "approval.json")
    assert approval["status"] == "human_approved_frozen"
    assert all(sha(HELD / f) == h for f, h in approval["sha256"].items()), "held-out Golden or sources changed"


def inputs(ticker):
    if ticker not in ("SHW", "VZ"):
        return bc56_run.inputs(ticker)
    held_out_approved()
    s = read(HELD / "sources.json")["companies"][ticker]
    target, prior = s["target"], s["prior"]
    sel = target["selected"]
    f = {"cik": s["cik"], "accession": sel["accessionNumber"], "stem": sel["primaryDocument"][:-4],
         "filed": sel["filingDate"], "current": target["cover"]["period_end"], "prior": prior["cover"]["period_end"],
         "url": target["url"], "sha256": target["sha256"]}
    files = {target["url"]: ROOT / target["file"], s["company_facts"]["url"]: ROOT / s["company_facts"]["file"],
             prior["url"]: ROOT / prior["file"]}
    for kind in ("target", "prior", "company_facts"):
        assert sha(ROOT / s[kind]["file"]) == s[kind]["sha256"], kind
    row = lambda x: {k: x["selected"][k] for k in ("form", "reportDate", "filingDate", "accessionNumber", "primaryDocument")}  # noqa: E731
    return f, files, [row(target), row(prior)]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("ticker", choices=sorted(TITLES))
    cli.add_argument("--preflight", action="store_true", help="Check pinned inputs and fingerprint; no API, no ledger write")
    args = cli.parse_args()
    ticker, preflight_only = args.ticker, args.preflight
    OUTPUT = HERE / f"live-{ticker}"
    PREFIX = f"bc61-{EXPECTED[:8]}/{ticker}"
    RUN = HERE / ticker
    frozen = read(FROZEN / "candidate-fingerprint.json")
    candidate = frozen["runtime_tree_sha256"]
    assert candidate == EXPECTED
    if "freeze" not in frozen and not preflight_only:
        raise IntegrationStop("Runtime not frozen: project developer approval required before paid runs.")
    assert all(sha(ROOT / p) == h for p, h in frozen["runtime_sha256"].items())
    assert hashlib.sha256(json.dumps(frozen["runtime_sha256"], sort_keys=True).encode()).hexdigest() == candidate
    assert all(sha(ROOT / p) == h for p, h in frozen["validation_artifacts_sha256"].items())
    suite = ET.parse(REGRESSION).getroot().find("testsuite").attrib
    assert suite["tests"] == "277" and suite["errors"] == suite["failures"] == "0"
    settings, raw_files, entries = inputs(ticker)
    requests = {url: p.read_bytes() for url, p in raw_files.items()}
    cik = settings["cik"]
    sec = {"https://www.sec.gov/files/company_tickers.json": {"0": {"ticker": ticker, "cik_str": cik, "title": TITLES[ticker]}},
           f"https://data.sec.gov/submissions/CIK{cik:010d}.json": {"cik": cik, "filings": {
               "recent": {k: [row[k] for row in entries] for k in entries[0]}}}}
    requests.update({url: json.dumps(v).encode() for url, v in sec.items()})
    if preflight_only:
        print(json.dumps({"ticker": ticker, "runtime": candidate[:8], "frozen": "freeze" in frozen,
                          "filings": [(e["reportDate"], e["accessionNumber"]) for e in entries],
                          "pinned_requests": len(requests)}), flush=True)
        return
    RUN.mkdir(exist_ok=True)

    def ledger_state():
        with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
            rows = db.execute("select stage,model,reserved,charged,status,usage from calls where stage like ? order by id",
                              (PREFIX + "/%",)).fetchall()
        return total, [dict(stage=a, model=b, reserved=c, charged=d, status=e, usage=json.loads(u) if u else None)
                       for a, b, c, d, e, u in rows]

    before, prior = ledger_state()
    if prior or OUTPUT.exists():
        raise IntegrationStop(f"{ticker} already attempted; no retry.")
    assert TOTAL_CAP-before >= ROUND_CAP == 500_000_000
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise IntegrationStop("OPENAI_API_KEY unavailable.")
    ceiling = frozen["freeze"]["ledger_ceiling_nanodollars"]  # USD 0.30 for all five companies together
    if before >= ceiling:
        raise IntegrationStop("BC-61 E2E hard cap reached.")
    ledger = Ledger(LEDGER, limit=min(TOTAL_CAP, before + ROUND_CAP, ceiling))
    save(RUN / "preflight.json", {
        "runtime_tree_sha256": candidate, "fingerprint_sha256": sha(FROZEN / "candidate-fingerprint.json"),
        "regression_sha256": sha(REGRESSION), "filings": entries,
        "benchmark_role": "regression" if ticker == "VZ" else "held_out" if ticker == "SHW" else "development",
        "sources": {url: {"file": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}
                    for url, path in raw_files.items()},
        "embedding_cache": "none; fresh production embeddings",
        "ledger_before_nanodollars": before, "total_cap_nanodollars": TOTAL_CAP,
        "round_cap_nanodollars": ROUND_CAP, "effective_ceiling_nanodollars": ledger.limit,
    })
    (RUN / "raw-chat").mkdir()
    trace, sources_read = [], []
    state = {"qid": "filing", "phase": "embedding"}

    def local_sec(request, **kw):
        if request.full_url not in requests:
            raise IntegrationStop(f"SEC request outside pinned {ticker} inputs.")
        sources_read.append(request.full_url)
        result = io.BytesIO(requests[request.full_url])
        result.status = 200
        return result

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            phase = "embedding" if request.url.path.endswith("/embeddings") else state["phase"]
            stage = f"{PREFIX}/{state['qid']}/{phase}"
            item = {"stage": stage}
            trace.append(item)
            start = time.perf_counter()
            try:
                response = gated_send(httpx2.Client.send, ledger, stage, self, request, **kwargs)
                item["http_status"] = response.status_code
                if not response.is_success:
                    raise IntegrationStop(f"{stage}: HTTP {response.status_code}")
                if phase != "embedding":
                    file = RUN / "raw-chat" / f"{len(trace):03d}-{state['qid']}-{phase}.json"
                    file.write_bytes(response.content)
                    item["raw"] = file.relative_to(RUN).as_posix()
                    if response.json()["choices"][0]["finish_reason"] != "stop":
                        raise IntegrationStop(f"{stage}: incomplete response")
                return response
            except Exception as error:
                raise IntegrationStop(f"{stage}: {type(error).__name__}") from error
            finally:
                item["seconds"] = time.perf_counter() - start

    sdk, chat, invoke = app.OpenAI, app.ChatOpenAI, app.invoke
    context, collect = app.question_context, app.company_collect
    deduplicate = app.deduplicate_ranked
    last_ranked = []

    def capture_ranked(rows, **kw):
        result = deduplicate(rows, **kw)
        last_ranked[:] = [{"rank": i, "id": r["passage"]["id"], "cosine": float(r["score"])}
                          for i,r in enumerate(result, 1)]
        return result

    def model(model, effort, cap, output, prompt, payload, details):
        state["phase"] = "final" if output is app.EvidenceAnswer else "sol" if model == app.SOL else "mini"
        return invoke(model, effort, cap, output, prompt, payload, details)

    def start_question(qid, *args):
        state["qid"] = qid
        last_ranked.clear()
        return context(qid, *args)

    def collect_question(ctx, qid, record):
        if last_ranked:
            record["top15_scores"] = list(last_ranked)
        collect(ctx, qid, record)
        if record["status"] != "completed":
            raise IntegrationStop(f"{qid}: {record['status']}")

    def dispatch(command, *, cwd, check):
        assert Path(command[1]).resolve() == ROOT / "scripts/run_s3_graph.py"
        values = dict(zip(command[2::2], command[3::2], strict=True))
        assert values == {"--ticker": ticker, "--cik": str(cik), "--accession": settings["accession"],
                          "--stem": settings["stem"], "--filed": settings["filed"], "--current": settings["current"],
                          "--prior": settings["prior"], "--output": str(OUTPUT)}
        save(RUN / "one-click-dispatch.json", {"argv": command})
        run_s3_graph.main(command[2:])
        return subprocess.CompletedProcess(command, 0)

    start = time.perf_counter()
    stop = None
    try:
        with (
            Metered(timeout=100, follow_redirects=False) as transport,
            patch.object(one_click, "urlopen", local_sec), patch.object(app, "urlopen", local_sec),
            patch.object(one_click.subprocess, "run", dispatch),
            patch.object(sys, "argv", [one_click.__file__, ticker, "--output", str(OUTPUT)]),
            patch.object(app, "OpenAI", lambda **kw: sdk(http_client=transport, base_url="https://api.openai.com/v1", **kw)),
            patch.object(app, "ChatOpenAI", lambda **kw: chat(http_client=transport, base_url="https://api.openai.com/v1", **kw)),
            patch.object(app, "invoke", model), patch.object(app, "question_context", start_question),
            patch.object(app, "company_collect", collect_question),
            patch.object(app, "deduplicate_ranked", capture_ranked),
        ):
            one_click.main()
    except (Exception, SystemExit, BudgetStop, IntegrationStop) as error:
        stop = {"kind": type(error).__name__, "reason": str(error)}
        if all((OUTPUT / name).exists() for name in ("settings.json", "structured.json", "fiscal-metadata.json", "selection.json")):
            app.generate_report(OUTPUT)
    assert all(sha(ROOT / f) == h for f,h in frozen["runtime_sha256"].items())
    after, calls = ledger_state()
    save(RUN / "execution.json", {"status": "stopped" if stop else "completed", "stop": stop,
         "elapsed_seconds": time.perf_counter() - start, "http_timings": trace,
         "sec_responses_replayed": sources_read, "new_sec_requests": 0, "ledger_calls": calls,
         "ledger_before_nanodollars": before, "ledger_after_nanodollars": after})
    print(json.dumps({"stop": stop, "calls": len(calls), "ledger_after_nanodollars": after}), flush=True)



if __name__ == "__main__":
    main()
