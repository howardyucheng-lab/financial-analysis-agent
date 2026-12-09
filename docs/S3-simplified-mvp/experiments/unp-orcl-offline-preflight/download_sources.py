"""Save SEC Company Facts, submissions and the FY2024 10-K for UNP and ORCL.

Public SEC downloads only; no model or embedding API. The User-Agent comes from the
project's SEC_USER_AGENT setting and is never written to disk. Existing files are
not overwritten.
"""

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PRE = HERE.parent / "three-company-golden-preflight"
sys.path.insert(0, str(ROOT / "scripts"))

from fiscal_metadata import cover, select_prior  # noqa: E402


def fetch(url, agent):
    with urlopen(Request(url, headers={"User-Agent": agent}), timeout=60) as response:
        data = response.read()
        status = response.status
    time.sleep(0.25)  # Stay well under SEC's fair-access rate.
    return data, status


def save(path, data):
    if path.exists():
        raise FileExistsError(path)
    path.write_bytes(data)
    return {"file": path.relative_to(ROOT).as_posix(), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def main():
    load_dotenv(ROOT / ".env")
    agent = os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    if not agent:
        raise SystemExit("SEC_USER_AGENT is required")
    manifest = json.loads((PRE / "filings.json").read_bytes())
    out_root = HERE / "sources"
    out_root.mkdir(exist_ok=True)
    record = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "companies": {}}
    for ticker in ("UNP", "ORCL"):
        filing = manifest[ticker]
        folder = out_root / ticker
        folder.mkdir(exist_ok=False)
        cik = filing["cik"]
        entry = {}
        facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        data, status = fetch(facts_url, agent)
        facts = json.loads(data)
        assert int(facts["cik"]) == cik, "Company Facts CIK mismatch"
        entry["company_facts"] = {"url": facts_url, "status": status, **save(folder / f"{ticker}.json", data)}

        sub_url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
        data, status = fetch(sub_url, agent)
        submissions = json.loads(data)
        assert int(submissions["cik"]) == cik, "Submissions CIK mismatch"
        entry["submissions"] = {"url": sub_url, "status": status, **save(folder / "submissions.json", data)}

        # Same selection rule as the formal entry point.
        candidates = select_prior(submissions, filing["prior"], filing["filed"])
        if not candidates:
            raise SystemExit(f"{ticker}: no FY2024 10-K in recent submissions")
        prior = candidates[0]
        prior_url = (f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                     f"{prior['accessionNumber'].replace('-', '')}/{prior['primaryDocument']}")
        data, status = fetch(prior_url, agent)
        meta = cover(data, prior_url)
        assert meta["status"] == "verified" and meta["period_end"] == filing["prior"], meta
        entry["prior_10k"] = {"url": prior_url, "status": status, "selected": prior,
                              "candidates": len(candidates), "cover": meta,
                              **save(folder / f"{ticker}-prior-10k.html", data)}
        record["companies"][ticker] = entry
    (HERE / "sources.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
