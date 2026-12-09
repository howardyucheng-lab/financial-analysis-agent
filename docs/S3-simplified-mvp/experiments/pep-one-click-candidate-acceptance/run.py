"""One real PEP one-click acceptance with frozen SEC inputs and an isolated ledger."""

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
from zipfile import ZipFile

import httpx2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(EX / "final-answer-step5")]
from acceptance import fingerprint, read, save, sha
import run_s3_mvp as app
import run_s3_one_click as one_click
from s3_acceptance_budget import BudgetStop, Ledger, gated_send

TOTAL_CAP = 2_000_000_000
ROUND_CAP = 500_000_000
STAGE = "pep-fy2025-one-click"
SOURCE = EX / "mvp-cross-company-holdout-preflight/holdout-source-cache.zip"
LEDGER = HERE / "e2e-budget.sqlite"
OUTPUT = HERE / "live-01"
ACCESSION = "0000077476-26-000007"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def sources():
    with ZipFile(SOURCE) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        prior = json.loads(archive.read("prior-manifest.json"))["PEP"]
        items = {name: manifest[name] for name in ("PEP.html", "PEP.json")}
        items["PEP-prior.html"] = prior
        raw = {}
        for name, source in items.items():
            data = archive.read(name)
            assert hashlib.sha256(data).hexdigest() == source["sha256"]
            raw[source["url"]] = data
    current = {"form": "10-K", "reportDate": "2025-12-27", "filingDate": "2026-02-03",
               "accessionNumber": ACCESSION, "primaryDocument": "pep-20251227.htm"}
    recent = {key: [value, prior["filing"][key]] for key, value in current.items()}
    sec = {
        "https://www.sec.gov/files/company_tickers.json":
            {"0": {"ticker": "PEP", "cik_str": 77476, "title": "PepsiCo, Inc."}},
        "https://data.sec.gov/submissions/CIK0000077476.json":
            {"cik": 77476, "filings": {"recent": recent}},
    }
    requests = {**raw, **{url: json.dumps(data).encode() for url, data in sec.items()}}
    return requests, items


def ledger_rows():
    with closing(sqlite3.connect(LEDGER.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        rows = db.execute("select stage,model,reserved,charged,status,usage from calls order by id").fetchall()
    keys = ("stage", "model", "reserved", "charged", "status", "usage")
    return total, [{**dict(zip(keys, row)), "usage": json.loads(row[-1]) if row[-1] else None} for row in rows]


def preflight(items, requests):
    data = fingerprint()
    suite = ET.parse(HERE / "regression.xml").getroot().find("testsuite").attrib
    assert int(suite["tests"]) == 181 and all(int(suite[k]) == 0 for k in ("errors", "failures", "skipped"))
    data.update(
        acceptance_harness_sha256=sha(Path(__file__)),
        regression={"sha256": sha(HERE / "regression.xml"), "summary": suite},
        archive_sha256=sha(SOURCE), source_files=items,
        source_responses_sha256={url: hashlib.sha256(raw).hexdigest() for url, raw in requests.items()},
        mini={"model": app.MINI, "effort": "none", "max_output": 2600,
              "prompt_sha256": hashlib.sha256(app.span.PROMPT.encode()).hexdigest(),
              "schema_sha256_by_size": {str(n): digest(app.schema(n).model_json_schema()) for n in range(1, 16)}},
        sol={"model": app.SOL, "effort": "medium", "max_output": 5200,
             "prompt_sha256": hashlib.sha256(app.semantic.prompt.encode()).hexdigest(),
             "schema_sha256": digest(app.semantic.Review.model_json_schema())},
        embedding={"model": app.EMBED, "reuse": False},
        final={"model": app.MINI, "effort": "none", "max_output": 2600},
    )
    return data


class IntegrationStop(BaseException):
    pass


def execute(requests):
    total, previous = ledger_rows()
    if previous:
        raise IntegrationStop("This independent ledger already recorded a call.")
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise IntegrationStop("OPENAI_API_KEY unavailable.")
    if OUTPUT.exists():
        raise IntegrationStop("Output directory exists; no retry.")
    ledger = Ledger(LEDGER, limit=min(TOTAL_CAP, total + ROUND_CAP))
    save(HERE / "budget-start.json", {"ledger": LEDGER.name, "total_cap_nanodollars": TOTAL_CAP,
         "round_cap_nanodollars": ROUND_CAP, "before_nanodollars": total,
         "effective_limit_nanodollars": ledger.limit})
    raw_dir = HERE / "raw-chat"
    raw_dir.mkdir()
    http = []
    stages = {"question": "filing", "phase": "embedding"}
    sources_read = []

    def local_sec(request, **kwargs):
        url = request.full_url
        if url not in requests:
            raise IntegrationStop("Unexpected SEC request outside frozen filing inputs.")
        sources_read.append(url)
        response = io.BytesIO(requests[url])
        response.status = 200
        return response

    class Metered(httpx2.Client):
        def send(self, request, **kwargs):
            kind = request.url.path
            phase = "embedding" if kind.endswith("/embeddings") else stages["phase"]
            label = f"{STAGE}/{stages['question']}/{phase}"
            item = {"stage": label, "status": "attempted"}
            http.append(item)
            start = time.perf_counter()
            try:
                response = gated_send(httpx2.Client.send, ledger, label, self, request, **kwargs)
                item["http_status"] = response.status_code
                if not response.is_success:
                    raise IntegrationStop(f"{label}: HTTP {response.status_code}.")
                item["status"] = "success"
                if phase != "embedding":
                    file = raw_dir / f"{len(http):03d}-{stages['question']}-{phase}.json"
                    file.write_bytes(response.content)
                    item["response_file"] = file.relative_to(HERE).as_posix()
                    if response.json()["choices"][0]["finish_reason"] != "stop":
                        raise IntegrationStop(f"{label}: incomplete model output.")
                return response
            except (Exception, BudgetStop, IntegrationStop) as error:
                item["status"] = type(error).__name__
                if isinstance(error, (BudgetStop, IntegrationStop)):
                    raise
                raise IntegrationStop(f"{label}: {type(error).__name__}.") from error
            finally:
                item["seconds"] = time.perf_counter() - start

    invoke = app.invoke
    question = app.run_question
    sdk, chat = app.OpenAI, app.ChatOpenAI

    def trace_invoke(model, effort, cap, output, prompt, payload, record):
        stages["phase"] = "final" if output is app.EvidenceAnswer else "sol" if model == app.SOL else "mini"
        return invoke(model, effort, cap, output, prompt, payload, record)

    def trace_question(qid, question_def, company, docs, vectors, client, args, record):
        stages["question"] = qid
        try:
            question(qid, question_def, company, docs, vectors, client, args, record)
            if "evaluation_error" in record:
                raise IntegrationStop(f"{qid}: evidence evaluation error.")
        except (Exception, BudgetStop, IntegrationStop) as error:
            record.update(status="error", error=f"{type(error).__name__}: {error}")
            app.dump(OUTPUT / f"{qid}.json", record)
            if isinstance(error, (BudgetStop, IntegrationStop)):
                raise
            raise IntegrationStop(f"{qid}: {type(error).__name__}.") from error

    def dispatch(command, *, cwd, check):
        if Path(command[1]).resolve() != ROOT / "scripts/run_s3_mvp.py":
            raise IntegrationStop("One-click did not dispatch the current official module.")
        values = dict(zip(command[2::2], command[3::2], strict=True))
        if values != {"--ticker": "PEP", "--cik": "77476", "--accession": ACCESSION,
                      "--stem": "pep-20251227", "--filed": "2026-02-03", "--current": "2025-12-27",
                      "--prior": "2024-12-28", "--output": str(OUTPUT)}:
            raise IntegrationStop("Unexpected official arguments.")
        save(HERE / "one-click-dispatch.json", {"argv": command, "runtime_root": str(cwd)})
        with patch.object(sys, "argv", command[1:]):
            app.main()
        return subprocess.CompletedProcess(command, 0)

    start = time.perf_counter()
    stopped = None
    try:
        with (
            Metered(timeout=100, follow_redirects=False) as transport,
            patch.object(one_click, "urlopen", local_sec),
            patch.object(app, "urlopen", local_sec),
            patch.object(one_click.subprocess, "run", dispatch),
            patch.object(sys, "argv", [one_click.__file__, "PEP", "--output", str(OUTPUT)]),
            patch.object(app, "OpenAI", lambda **kw: sdk(http_client=transport, base_url="https://api.openai.com/v1", **kw)),
            patch.object(app, "ChatOpenAI", lambda **kw: chat(http_client=transport, base_url="https://api.openai.com/v1", **kw)),
            patch.object(app, "invoke", trace_invoke),
            patch.object(app, "run_question", trace_question),
        ):
            one_click.main()
    except (Exception, SystemExit, BudgetStop, IntegrationStop) as error:
        stopped = {"type": type(error).__name__, "message": str(error)}
        if OUTPUT.exists() and all((OUTPUT / f).exists() for f in (
            "settings.json", "structured.json", "fiscal-metadata.json", "selection.json",
        )):
            app.generate_report(OUTPUT)
    finally:
        after, calls = ledger_rows()
        save(HERE / "execution.json", {"status": "stopped" if stopped else "completed", "stop": stopped,
             "elapsed_seconds": time.perf_counter() - start, "http_timings": http,
             "sec_responses_replayed": sources_read, "new_sec_requests": 0,
             "ledger_committed_nanodollars": after, "ledger_calls": calls})
        print(json.dumps({"stop": stopped, "calls": len(calls), "committed_nanodollars": after}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    requests, items = sources()
    frozen = preflight(items, requests)
    if args.prepare:
        if LEDGER.exists():
            raise SystemExit("Independent ledger already exists.")
        Ledger(LEDGER, limit=TOTAL_CAP)
        assert ledger_rows() == (0, [])
        save(HERE / "fingerprint.json", frozen)
        print(json.dumps({"runtime": frozen["runtime_tree_sha256"], "ledger_usd": 0,
                          "e2e_total_cap_usd": 2, "pep_round_cap_usd": 0.5}))
    else:
        assert read(HERE / "fingerprint.json") == frozen
        execute(requests)
