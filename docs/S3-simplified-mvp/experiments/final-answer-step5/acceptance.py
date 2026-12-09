"""Replay saved retrieval and Mini, then call only the frozen production Final Answer."""

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

import httpx2
import numpy as np
from bs4 import BeautifulSoup
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
EX = HERE.parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app
from s3_acceptance_budget import LIMIT, BudgetStop, Ledger, gated_send

CAT_SAVED = EX / "bc44-cat-scope-diagnosis/scope-live.json"
CAT_ARCHIVE = EX / "mvp-cross-company-holdout-preflight/bc49-section-metadata/CAT-source.zip"
APPLE_SAVED = EX / "stage6c-e2e-regression/raw/AAPL-Q_REV_001.json"
APPLE_SCOPE = EX / "stage6c-evidence-scope/raw/AAPL-Q_REV_001.json"
APPLE_ARCHIVE = EX / "s3-stage6b-cross-company/source-cache.zip"
STAGE = "s3-mvp-step5-final"
STEPS = {"CAT": "Q_OCF_001", "AAPL": "Q_REV_001"}


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def fingerprint():
    previous = read(EX / "mvp-cross-company-holdout-preflight/preflight-baseline.json")
    paths = {ROOT / f for f in previous["code_sha256"]}
    paths.update({ROOT / f for f in (
        "scripts/run_s3_full_selected_batch.py", "scripts/review_concept_mapping.py",
        "pyproject.toml", "docs/S3-simplified-mvp/experiments/s3-stage6c-integration/stage6c_adapter.py",
        "docs/S3-simplified-mvp/experiments/s3-stage6b-cross-company/stage6b_prototype.py",
        "docs/S3-simplified-mvp/experiments/stage6c-final-output-refinement/run.py",
    )})
    paths.update((ROOT / "src/financial_analysis_agent").rglob("*.py"))
    manifest = {f.relative_to(ROOT).as_posix(): sha(f) for f in sorted(paths)}
    assert all(b"llm_verified_scope" not in f.read_bytes() and b"sol-scope-override" not in f.read_bytes()
               for f in paths if f.suffix == ".py")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return {"git_head": head, "basis": "current working tree content",
            "runtime_tree_sha256": hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest(),
            "runtime_sha256": manifest,
            "final_prompt_sha256": hashlib.sha256(app.FINAL.encode()).hexdigest(),
            "final_schema_sha256": hashlib.sha256(json.dumps(app.EvidenceAnswer.model_json_schema(), sort_keys=True).encode()).hexdigest(),
            "final_model": app.MINI}


def corroborate_cat(raw, row, filing):
    """Check the saved Company Facts matching row against current original iXBRL."""
    s = app.structured
    soup = BeautifulSoup(raw, "html.parser")
    tables, _ = s.find_statements(soup)
    index, table = tables["flow"]
    assert index == row["table_number"]
    contexts = s.read_contexts(soup, 18230)
    units = {u["id"] for u in soup.find_all("xbrli:unit")
             if [s.normalized(tag).lower() for tag in u.find_all("xbrli:measure")] == ["iso4217:usd"]}
    dates = list(row["values"])
    # Reuse the values and filing coordinates returned by the saved Company Facts run.
    gaap = {s.OCF: {"units": {"USD": [
        {"accn": filing["accession"], "form": "10-K", "filed": filing["filing_date"], "end": end,
         "start": row["values"][end]["period_start"], "val": value}
        for end in dates for value in row["values"][end]["api_values"]
    ]}}}
    values, error = s.verify_row(s.table_rows(table)[row["row_number"] - 1], {s.OCF}, contexts, units,
                                 dates, False, None, gaap, filing["accession"], filing["filing_date"],
                                 filing["source_url"])
    assert error is None and values == row["values"], (error, values)


def prepare_case(ticker):
    qid = STEPS[ticker]
    if ticker == "CAT":
        saved = read(CAT_SAVED)
        with ZipFile(CAT_ARCHIVE) as archive:
            raw = archive.read("CAT.html")
        row, = saved["structured_rows"]
        filing = {k: row[k] for k in ("accession", "source_url", "filing_date", "ticker")}
        corroborate_cat(raw, row, filing)
        company = {"filing": filing, "rows": [row], "dates": sorted(row["values"])}
        meta = saved["fiscal_metadata"]
        candidates = saved["candidates"]
        mini = saved["mini"]["parsed"]
    else:
        saved = read(APPLE_SAVED)
        with tempfile.TemporaryDirectory() as temp, ZipFile(APPLE_ARCHIVE) as archive:
            temp = Path(temp)
            raw = archive.read("AAPL.html")
            (temp / "AAPL.html").write_bytes(raw)
            (temp / "AAPL.json").write_bytes(archive.read("AAPL.json"))
            company = app.structured.run_company(temp, ticker, app.structured.FILINGS[ticker])
        filing = company["filing"]
        meta = read(APPLE_SCOPE)["final_inputs"]["comparison_period"]
        meta = {key: {**value, "status": "verified", "fiscal_period": "FY", "source_url": filing["source_url"]}
                for key, value in meta.items()}
        candidates = saved["final_inputs"]["evidence"]
        mini = saved["raw_evaluator"]
    company["requirements"] = app.structured.evaluate(company)
    r1 = company["requirements"][qid]["R1"]
    assert r1["status"] == "Pass"
    cover = app.cover(raw, filing["source_url"])
    assert cover["status"] == "verified" and cover["period_end"] == meta["target"]["period_end"]
    assert cover["fiscal_year"] == meta["target"]["fiscal_year"]
    assert set(r1["rows"][0]["values"]) == {value["period_end"] for value in meta.values()}
    for value in meta.values():
        value["verified_period_starts"] = [r1["rows"][0]["values"][value["period_end"]]["period_start"]]
    company["financial_scope_definitions"] = app.filing_scope_definitions(raw)
    docs = app.paragraphs(raw.decode("utf-8-sig"), filing)
    req, = [row for row in mini["requirement_evaluations"] if row["requirement_id"] == "R2"]
    nominated = app.cause_links({**req, "passages": mini["passages"]},
                                [link for link in mini["links"] if link["requirement_id"] == "R2"],
                                len(candidates))
    active = {span["index"] for span in nominated}
    refresh = []
    for index, candidate in enumerate(candidates):
        if "-t" in candidate["id"].split(filing["accession"])[-1]:
            assert ticker == "AAPL" and candidate["id"] == r1["rows"][0]["evidence_id"]
            continue
        matches = [doc for doc in docs if doc["id"] == candidate["id"] and doc["text"] == candidate["text"]]
        if not matches:
            matches = [doc for doc in docs if doc["text"] == candidate["text"]]
        if not matches:
            matches = [doc for doc in docs if candidate["text"] in doc["text"]]
        if len(matches) != 1:
            assert index + 1 not in active, (ticker, candidate["id"], len(matches))
            refresh.append({"saved_id": candidate["id"], "status": "unresolved_inactive_candidate",
                            "match_count": len(matches)})
            continue
        current, = matches
        assert candidate["source_url"].split("#")[0] == current["source_url"]
        refresh.append({"saved_id": candidate["id"], "current_id": current["id"],
                        "saved_path": candidate.get("section_path"), "current_path": current["section_path"],
                        "text_exact": candidate["text"] == current["text"]})
        candidates[index] = {**candidate, "section_path": current["section_path"]}
    question = read(EX.parent / "question-bank-s3-draft.json")["questions"][qid]
    return company, meta, candidates, mini, question, refresh


def run_case(ticker, prepared, final):
    company, meta, candidates, mini, question, _ = prepared
    qid = STEPS[ticker]
    record = {"question": question["question"]}
    def invoke(model, effort, budget, output, prompt, payload, details):
        if output is app.EvidenceAnswer:
            return final(model, effort, budget, output, prompt, payload, details)
        assert model == app.MINI, "A new upstream model call is outside Step 5"
        details["source"] = "saved_mini_response"
        return mini
    args = SimpleNamespace(current=meta["target"]["period_end"], prior=meta["prior"]["period_end"],
                           fiscal_metadata=meta)
    with (
        patch.object(app, "embed", lambda *a, **k: np.zeros((1, 1))),
        patch.object(app, "rank_passages", lambda *a, **k: [{"passage": p} for p in candidates]),
        patch.object(app, "deduplicate_ranked", lambda rows, **k: rows),
        patch.object(app, "invoke", invoke),
    ):
        app.run_question(qid, question, company, candidates, np.zeros((len(candidates), 1)), None, args, record)
    assert "final_input" in record and "evaluation_error" not in record, record.get("evaluation_error")
    return record


def offline_record(ticker, prepared):
    record = run_case(ticker, prepared, lambda *a: {"claims": [], "open_questions": []})
    roles = {row["id"].rsplit("-", 1)[-1]: row["role"] for row in record["scope_authorization"]}
    state = record["final_input"]["evidence_authorization"]["R2"]["state"]
    if ticker == "CAT":
        assert roles == {"p0342": None, "p0323": "direct"} and state == "supported"
        assert "p0342" not in json.dumps(record["final_input"])
    else:
        assert roles == {"p0287": "partial"} and state == "partial" and record["information_gaps"]
        assert "p0203" not in json.dumps(record["final_input"])
    return record


def budget(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        total, = db.execute("select coalesce(sum(coalesce(charged,reserved)),0) from calls").fetchone()
        calls = db.execute("select stage,model,reserved,charged,status,usage from calls where stage like ? order by id",
                           (STAGE + "/%",)).fetchall()
    return total, calls


def estimate(payload):
    """Measure the production HTTP body with a transport that cannot send requests."""
    class Captured(BaseException):
        pass
    result = {}
    class Capture(httpx2.Client):
        def send(self, request, **kwargs):
            data = request.read()
            result["wire_bytes"] = len(data)
            body = json.loads(data)
            cap = body.get("max_completion_tokens", body.get("max_tokens"))
            assert cap == 2600
            result["reserved_nanodollars"] = (len(data) + 4160) * 750 + cap * 4500
            raise Captured
    actual = app.ChatOpenAI
    with Capture() as client, patch.object(app, "ChatOpenAI",
                                            lambda **kw: actual(http_client=client, api_key="local-placeholder", **kw)):
        try:
            app.invoke(app.MINI, "none", 2600, app.EvidenceAnswer, app.FINAL, payload, {})
        except Captured:
            pass
    assert result
    return result


def main(args):
    prepared = {ticker: prepare_case(ticker) for ticker in STEPS}
    replays = {ticker: offline_record(ticker, fixture) for ticker, fixture in prepared.items()}
    fp = fingerprint()
    total, prior = budget(args.ledger)
    if args.prepare:
        suite = ET.parse(HERE / "regression.xml").getroot().find("testsuite")
        assert int(suite.attrib["tests"]) > 0 and not any(int(suite.attrib[key]) for key in ("failures", "errors"))
        fp["regression"] = {"sha256": sha(HERE / "regression.xml"), "summary": suite.attrib}
        fp["input_sha256"] = {p.relative_to(ROOT).as_posix(): sha(p)
                              for p in (CAT_SAVED, CAT_ARCHIVE, APPLE_SAVED, APPLE_SCOPE, APPLE_ARCHIVE)}
        save(HERE / "fingerprint.json", fp)
        preflight = {ticker: {"metadata_mapping": prepared[ticker][-1], "final_input": rec["final_input"],
                              "scope_authorization": rec["scope_authorization"],
                              "estimate": estimate(rec["final_input"])} for ticker, rec in replays.items()}
        save(HERE / "preflight.json", {"cases": preflight, "shared_committed_nanodollars": total,
                                      "shared_remaining_nanodollars": LIMIT - total, "api_calls": 0})
        print(json.dumps({t: result["estimate"] for t, result in preflight.items()}))
        return

    stored = read(HERE / "fingerprint.json")
    assert all(stored[k] == v for k, v in fp.items())
    assert all(sha(ROOT / file) == value for file, value in stored["input_sha256"].items())
    preflight = read(HERE / "preflight.json")
    assert all(preflight["cases"][t]["final_input"] == rec["final_input"] for t, rec in replays.items())
    if prior:
        raise SystemExit("Step 5 already has ledger calls; no repeat dispatch.")
    # Reserve the two bounded calls before starting the round.
    ceiling = sum(x["estimate"]["reserved_nanodollars"] for x in preflight["cases"].values())
    if total + ceiling > LIMIT:
        raise SystemExit("Insufficient shared budget for the two frozen requests.")
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY unavailable; no dispatch.")
    ledger = Ledger(args.ledger, limit=min(LIMIT, total + ceiling))
    original = app.invoke
    (HERE / "live").mkdir(exist_ok=False)
    verdicts = {}
    for ticker, fixture in prepared.items():
        folder = HERE / "live" / ticker
        folder.mkdir()
        class Metered(httpx2.Client):
            def send(self, request, **kwargs):
                result = gated_send(httpx2.Client.send, ledger, f"{STAGE}/{ticker}", self, request, **kwargs)
                if result.is_success:
                    with (folder / "final-raw.json").open("xb") as file:
                        file.write(result.content)
                return result
        def final(model, effort, cap, output, prompt, payload, details):
            assert payload == replays[ticker]["final_input"]
            wrapper = app.ChatOpenAI
            with Metered(timeout=100, follow_redirects=False) as client, patch.object(
                app, "ChatOpenAI", lambda **kwargs: wrapper(http_client=client, base_url="https://api.openai.com/v1", **kwargs)
            ):
                return original(model, effort, cap, output, prompt, payload, details)
        try:
            record = run_case(ticker, fixture, final)
            record["status"] = "completed"
            save(folder / f"{STEPS[ticker]}.json", record)
            company, meta, _, _, _, _ = fixture
            save(folder / "settings.json", {"ticker": ticker})
            save(folder / "structured.json", {"filing": company["filing"]})
            save(folder / "fiscal-metadata.json", meta)
            save(folder / "selection.json", {"questions": [STEPS[ticker]]})
            app.generate_report(folder)
            verdicts[ticker] = {"claims": len(record["claims"]), "gap_count": len(record["information_gaps"])}
        except (Exception, BudgetStop) as error:
            verdicts[ticker] = {"error_type": type(error).__name__}
            if isinstance(error, BudgetStop):
                break
        print(ticker, verdicts[ticker], flush=True)
    after, calls = budget(args.ledger)
    save(HERE / "live/summary.json", {"cases": verdicts, "shared_committed_after": after,
         "ledger_calls": [dict(zip(("stage", "model", "reserved", "charged", "status", "usage"), row)) for row in calls]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--ledger", type=Path, required=True)
    main(parser.parse_args())
