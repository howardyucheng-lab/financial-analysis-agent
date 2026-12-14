"""Draw the held-out companies with the baseline sampling rule and download their latest 10-K.

The seed, population revision and exclusions are those of ../v1.1-baseline/SAMPLING-RULE.zh-TW.md. The script
first reproduces the confirmed diagnostic and reserved lists, then takes the next rank of each sector. Only
filing metadata is read before selection; reserved companies' filings are never requested.
"""
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SEED = "62ed4fa39983f8e253298a374609b8f1bf66bdf8"
POPULATION = "https://en.wikipedia.org/w/index.php?title=List_of_S%26P_500_companies&oldid=1390039731"
USED = {18230, 21344, 27419, 50863, 51143, 77476, 89800, 100885, 104169, 200406, 320193, 732712, 789019,
        829224, 909832, 1045810, 1103982, 1341439}
KNOWN = {  # confirmed lists: diagnostic (rank 1; Industrials ranks 1-2) then reserved (next rank)
    "Communication Services": ["TKO", "GOOGL"], "Consumer Discretionary": ["RCL", "NCLH"],
    "Consumer Staples": ["GIS", "CASY"], "Energy": ["DVN", "CVX"], "Health Care": ["WST", "DVA"],
    "Industrials": ["RTX", "NOC", "FIX"], "Information Technology": ["MSI", "FSLR"],
    "Materials": ["CF", "STLD"], "Utilities": ["ED", "NEE"]}
UNAVAILABLE = {2115436: "ExxonMobil Holdings Corp has no 10-K under this CIK (recorded in COMPANY-LIST)"}


def get(url, agent):
    with urlopen(Request(url, headers={"User-Agent": agent}), timeout=60) as response:
        return response.read()


def population():
    soup = BeautifulSoup(get(POPULATION, "financial-analysis-research-script"), "html.parser")
    table = soup.find("table", id="constituents")
    header = [c.get_text(" ", strip=True) for c in table.find("tr").find_all(["th", "td"])]
    companies = {}
    for row in table.find_all("tr")[1:]:
        cells = dict(zip(header, (c.get_text(" ", strip=True) for c in row.find_all(["th", "td"]))))
        cik = int(cells["CIK"])
        companies.setdefault(cik, {"cik": cik, "ticker": cells["Symbol"], "name": cells["Security"],
                                   "sector": cells["GICS Sector"]})
    return companies


def rank(cik):
    return hashlib.sha256(f"{SEED}|{cik}".encode()).hexdigest()


def latest_10k(cik, agent):
    """Latest annual report with inline XBRL, from submissions metadata only."""
    data = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", agent))
    recent = data["filings"]["recent"]
    annual = [i for i, form in enumerate(recent["form"]) if form == "10-K"]
    if not annual or not recent["isInlineXBRL"][annual[0]]:
        return None
    at = annual[0]
    accession = recent["accessionNumber"][at]
    document = recent["primaryDocument"][at]
    return {"accession": accession, "filing_date": recent["filingDate"][at], "period_end": recent["reportDate"][at],
            "prior_period_end": recent["reportDate"][annual[1]] if len(annual) > 1 else None,
            "source_url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{document}"}


def main():
    load_dotenv(ROOT / ".env")
    agent = os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    if not agent:
        raise SystemExit("SEC_USER_AGENT is required.")
    companies = population()
    ranked = {}
    for company in companies.values():
        if company["sector"] not in ("Financials", "Real Estate") and company["cik"] not in USED:
            ranked.setdefault(company["sector"], []).append(company)
    chosen, skipped = [], []
    for sector, known in KNOWN.items():
        queue = sorted(ranked[sector], key=lambda c: rank(c["cik"]))
        queue = [c for c in queue if c["cik"] not in UNAVAILABLE]
        tickers = [c["ticker"] for c in queue]
        if tickers[:len(known)] != known:
            raise SystemExit(f"Cannot reproduce the confirmed list for {sector}: {tickers[:len(known) + 1]}")
        for company in queue[len(known):]:
            filing = latest_10k(company["cik"], agent)
            if filing is None:
                skipped.append({**company, "reason": "no 10-K with inline XBRL"})
                continue
            chosen.append({**company, **filing})
            break
    for company in chosen:
        folder = HERE / "live-heldout" / company["ticker"]
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{company['ticker']}.html"
        if not path.exists():
            path.write_bytes(get(company["source_url"], agent))
        data = path.read_bytes()
        company.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    record = {"seed": SEED, "population": POPULATION, "population_companies": len(companies),
              "reproduced_confirmed_lists": True, "skipped": skipped, "companies": chosen}
    (HERE / "heldout-companies.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    for c in chosen:
        print(c["sector"], c["ticker"], c["period_end"], f"{c['bytes'] / 1e6:.1f} MB")
    print("skipped", [(c["ticker"], c["reason"]) for c in skipped],
          "total MB", round(sum(c["bytes"] for c in chosen) / 1e6, 1), "population", len(companies))


if __name__ == "__main__":
    main()
