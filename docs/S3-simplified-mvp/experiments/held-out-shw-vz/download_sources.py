"""Save SEC sources for the held-out SHW and VZ cases: FY2025 and FY2024 10-K, Company Facts, submissions.

Public SEC downloads only; no model or embedding API. The User-Agent comes from the
project's SEC_USER_AGENT setting and is never written to disk. Existing files are
not overwritten. Filings are pinned by fiscal year, not "latest", so a later 10-K
cannot change the case.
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
sys.path.insert(0, str(ROOT / "scripts"))

from fiscal_metadata import cover  # noqa: E402

TICKERS = ("SHW", "VZ")
TARGET_YEAR, PRIOR_YEAR = 2025, 2024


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


def annual_10k(recent, year):
    """Same row filter as the one-click entry, pinned to one fiscal year by cover verification later."""
    rows = [{k: recent[k][i] for k in ("form", "reportDate", "filingDate", "accessionNumber", "primaryDocument")}
            for i, kind in enumerate(recent["form"])
            if kind == "10-K" and recent["reportDate"][i] and recent["primaryDocument"][i].lower().endswith(".htm")]
    return [r for r in rows if r["reportDate"][:4] == str(year)]


def main():
    load_dotenv(ROOT / ".env")
    agent = os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    if not agent:
        raise SystemExit("SEC_USER_AGENT is required")
    out_root = HERE / "sources"
    out_root.mkdir(exist_ok=True)
    tickers_raw, status = fetch("https://www.sec.gov/files/company_tickers.json", agent)
    listing = json.loads(tickers_raw)
    record = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "companies": {}}
    for ticker in TICKERS:
        matches = [r for r in listing.values() if r["ticker"].upper() == ticker]
        assert len(matches) == 1, f"{ticker}: ticker missing or ambiguous"
        cik, title = int(matches[0]["cik_str"]), matches[0]["title"]
        folder = out_root / ticker
        folder.mkdir(exist_ok=False)
        entry = {"cik": cik, "title": title}
        facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        data, status = fetch(facts_url, agent)
        assert int(json.loads(data)["cik"]) == cik, "Company Facts CIK mismatch"
        entry["company_facts"] = {"url": facts_url, "status": status, **save(folder / f"{ticker}.json", data)}
        sub_url = f"https://data.sec.gov/submissions/CIK{cik:010d}.json"
        data, status = fetch(sub_url, agent)
        recent = json.loads(data)["filings"]["recent"]
        entry["submissions"] = {"url": sub_url, "status": status, **save(folder / "submissions.json", data)}
        for label, year, name in (("target", TARGET_YEAR, f"{ticker}.html"), ("prior", PRIOR_YEAR, f"{ticker}-prior-10k.html")):
            candidates = annual_10k(recent, year)
            assert len(candidates) == 1, f"{ticker}: expected one FY{year} 10-K, found {len(candidates)}"
            row = candidates[0]
            url = (f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                   f"{row['accessionNumber'].replace('-', '')}/{row['primaryDocument']}")
            data, status = fetch(url, agent)
            meta = cover(data, url)
            assert meta["status"] == "verified" and meta["fiscal_year"] == year, (ticker, label, meta)
            entry[label] = {"url": url, "status": status, "selected": row, "cover": meta, **save(folder / name, data)}
        record["companies"][ticker] = entry
    (HERE / "sources.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for t, e in record["companies"].items():
        print(t, e["cik"], e["title"], e["target"]["selected"]["accessionNumber"], e["target"]["cover"]["period_end"],
              e["prior"]["selected"]["accessionNumber"], e["prior"]["cover"]["period_end"])


if __name__ == "__main__":
    main()
