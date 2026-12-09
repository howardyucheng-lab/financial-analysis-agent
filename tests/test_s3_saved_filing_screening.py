"""Saved PEP and JNJ filings through the CLI before the first model call."""

import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_s3_mvp as app

SOURCE = (ROOT / "docs/S3-simplified-mvp/experiments/mvp-cross-company-holdout-preflight"
          / "holdout-source-cache.zip")


class ReachedModelBoundary(Exception):
    pass


@pytest.mark.parametrize(("ticker", "cik", "accession", "stem", "filed", "current", "prior", "metric",
                          "values", "anchors", "available"), [
    ("PEP", 77476, "0000077476-26-000007", "pep-20251227", "2026-02-03", "2025-12-27", "2024-12-28",
     "operating_cash_flow", (12507000000, 12087000000), ("f-232", "f-231"), 9),
    ("JNJ", 200406, "0000200406-26-000016", "jnj-20251228", "2026-02-11", "2025-12-28", "2024-12-29",
     "revenue", (88821000000, 94193000000), ("f-161", "f-160"), 8),
])
def test_saved_filing_screening(
    tmp_path, monkeypatch, ticker, cik, accession, stem, filed, current, prior, metric, values, anchors, available
):
    if not SOURCE.exists():
        pytest.skip("Saved holdout source archive is unavailable")
    output = tmp_path / "screening"
    with ZipFile(SOURCE) as archive:
        source = {name: archive.read(name) for name in (
            f"{ticker}.html", f"{ticker}.json", f"{ticker}-prior.html", "prior-manifest.json",
        )}
    metadata = json.loads(source["prior-manifest.json"])[ticker]
    prior_parts = metadata["url"].split("/")
    compact = prior_parts[-2]
    previous = {
        "form": ["10-K"], "reportDate": [prior], "filingDate": [filed],
        "accessionNumber": [f"{compact[:10]}-{compact[10:12]}-{compact[12:]}"],
        "primaryDocument": [prior_parts[-1]],
    }

    def fetch(args, folder):
        for name in (f"{ticker}.html", f"{ticker}.json"):
            (folder / name).write_bytes(source[name])

    def read_saved_url(request, **kwargs):
        if request.full_url == metadata["url"]:
            return io.BytesIO(source[f"{ticker}-prior.html"])
        assert request.full_url == f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
        return io.BytesIO(json.dumps({"cik": cik, "filings": {"recent": previous}}).encode())

    def stop_before_model(**kwargs):
        raise ReachedModelBoundary

    monkeypatch.setenv("SEC_USER_AGENT", "offline-test")
    monkeypatch.setattr(app, "fetch", fetch)
    monkeypatch.setattr(app, "urlopen", read_saved_url)
    monkeypatch.setattr(app, "OpenAI", stop_before_model)
    monkeypatch.setattr(sys, "argv", [
        "run_s3_mvp.py", "--ticker", ticker, "--cik", str(cik), "--accession", accession,
        "--stem", stem, "--filed", filed, "--current", current, "--prior", prior, "--output", str(output),
    ])
    with pytest.raises(ReachedModelBoundary):
        app.main()

    screening = json.loads((output / "screening.json").read_bytes())
    facts = sorted((f for f in screening["selected_facts"] if f["name"] == metric), key=lambda f: f["period_end"])
    assert [(f["value"], f["source_url"].split("#")[-1]) for f in facts] == list(zip(values, anchors))
    assert all(f["accession"] == accession and f["unit"] == "USD" for f in facts)
    assert not any(f["name"] == metric for f in screening["missing"])
    statuses = {row["name"]: row["status"] for row in screening["screening"]["signals"]}
    assert sum(status != "unavailable" for status in statuses.values()) == available
    assert statuses["cash_flow_debt_deterioration"] == "unavailable"
    assert statuses["low_interest_coverage"] == "unavailable"
    questions = {row["question_id"] for row in screening["selection"]["questions"]}
    if ticker == "PEP":
        assert statuses["interest_coverage_deterioration"] == "unavailable"
        assert questions == {"Q_REV_001", "Q_OPI_001", "Q_NET_001", "Q_CA_001", "Q_CL_001"}
    else:
        assert {fact["concept"] for fact in facts} == {"us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"}
        assert statuses["operating_margin_deterioration"] == "unavailable"
        assert questions == {"Q_NET_001", "Q_OCF_001", "Q_OCF_003"}
