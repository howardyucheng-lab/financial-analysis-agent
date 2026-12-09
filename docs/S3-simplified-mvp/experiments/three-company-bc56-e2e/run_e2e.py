"""Formal one-click E2E for MDLZ, UNP or ORCL on frozen runtime ac22c780 (BC-56), with pinned saved SEC inputs."""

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

FROZEN = EX / "bc56-company-level-scope"
PRE = EX / "three-company-golden-preflight"
MDLZ = EX / "mdlz-holdout-e2e/sources"
UOP = EX / "unp-orcl-offline-preflight"
TITLES = {"MDLZ": "Mondelez International, Inc.", "UNP": "Union Pacific Corp", "ORCL": "Oracle Corp"}


def inputs(ticker):
    f = read(PRE / "filings.json")[ticker]
    target = {"form": "10-K", "reportDate": f["current"], "filingDate": f["filed"],
              "accessionNumber": f["accession"], "primaryDocument": f["stem"] + ".htm"}
    if ticker == "MDLZ":
        download, meta = read(MDLZ / "download.json"), read(MDLZ / "fiscal-metadata.json")
        files = {f["url"]: MDLZ / "MDLZ.html", download["json"]["url"]: MDLZ / "MDLZ.json",
                 meta["prior"]["source_url"]: MDLZ / "MDLZ-prior-10k.html"}
        facts = json.loads((MDLZ / "MDLZ.json").read_bytes())["facts"]["us-gaap"]
        _, compact, document = meta["prior"]["source_url"].rsplit("/", 3)[1:]
        accession = f"{compact[:10]}-{compact[10:12]}-{compact[12:]}"
        filed, = {r["filed"] for r in facts["Assets"]["units"]["USD"] if r.get("accn") == accession
                  and r.get("end") == meta["prior"]["period_end"] and r.get("form") == "10-K"}
        prior = {"form": "10-K", "reportDate": meta["prior"]["period_end"], "filingDate": filed,
                 "accessionNumber": accession, "primaryDocument": document}
    else:
        s = read(UOP / "sources.json")["companies"][ticker]
        for kind in ("company_facts", "prior_10k"):
            assert sha(ROOT / s[kind]["file"]) == s[kind]["sha256"], kind
        files = {f["url"]: PRE / "sources" / f"{ticker}.html",
                 s["company_facts"]["url"]: ROOT / s["company_facts"]["file"],
                 s["prior_10k"]["url"]: ROOT / s["prior_10k"]["file"]}
        prior = s["prior_10k"]["selected"]
    assert sha(files[f["url"]]) == f["sha256"]
    return f, files, [target, prior]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("ticker", choices=sorted(TITLES))
    ticker = cli.parse_args().ticker
    OUTPUT = HERE / f"live-{ticker}"
    PREFIX = f"frozen-ac22c780/{ticker}"
    RUN = HERE / ticker
    RUN.mkdir(exist_ok=True)
    frozen = read(FROZEN / "candidate-fingerprint.json")
    candidate = frozen["runtime_tree_sha256"]
    assert candidate == "ac22c7802be3cf6a4e77a2445e7b73c8a80771291b2684faa571c4b687b0e7c9"
    assert all(sha(ROOT / p) == h for p, h in frozen["runtime_sha256"].items())
    assert hashlib.sha256(json.dumps(frozen["runtime_sha256"], sort_keys=True).encode()).hexdigest() == candidate
    suite = ET.parse(FROZEN / "regression-final.xml").getroot().find("testsuite").attrib
    assert suite["tests"] == "228" and suite["errors"] == suite["failures"] == "0"
    settings, raw_files, entries = inputs(ticker)
    requests = {url: p.read_bytes() for url, p in raw_files.items()}
    cik = settings["cik"]
    sec = {"https://www.sec.gov/files/company_tickers.json": {"0": {"ticker": ticker, "cik_str": cik, "title": TITLES[ticker]}},
           f"https://data.sec.gov/submissions/CIK{cik:010d}.json": {"cik": cik, "filings": {
               "recent": {k: [row[k] for row in entries] for k in entries[0]}}}}
    requests.update({url: json.dumps(v).encode() for url, v in sec.items()})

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
    ledger = Ledger(LEDGER, limit=min(TOTAL_CAP, before + ROUND_CAP))
    save(RUN / "preflight.json", {
        "runtime_tree_sha256": candidate, "fingerprint_sha256": sha(FROZEN / "candidate-fingerprint.json"),
        "regression_sha256": sha(FROZEN / "regression-final.xml"), "filings": entries,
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
