"""Run the compiled S3 workflow using a ticker and the latest two annual filings."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from urllib.request import Request, urlopen
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "docs/S3-simplified-mvp").is_dir():
    ROOT = Path.home() / "Desktop/financial-analysis-agent"

def get_json(url, agent):
    with urlopen(Request(url, headers={"User-Agent": agent}), timeout=40) as response:
        return json.load(response)

def find_filings(ticker, agent):
    companies = get_json("https://www.sec.gov/files/company_tickers.json", agent)
    matches = [r for r in companies.values() if r["ticker"].upper() == ticker]
    if len(matches) != 1:
        raise ValueError("Ticker is missing or ambiguous in SEC company list")
    cik = int(matches[0]["cik_str"])
    recent = get_json(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", agent)["filings"]["recent"]
    rows = []
    for i, kind in enumerate(recent["form"]):
        if kind == "10-K" and recent["reportDate"][i] and recent["primaryDocument"][i].lower().endswith(".htm"):
            rows.append({key: recent[key][i] for key in ("reportDate", "filingDate", "accessionNumber", "primaryDocument")})
    rows.sort(key=lambda row: (row["reportDate"], row["filingDate"]), reverse=True)
    distinct = []
    for row in rows:
        if not any(old["reportDate"] == row["reportDate"] for old in distinct):
            distinct.append(row)
    if len(distinct) < 2:
        raise ValueError("Two annual 10-K filings were not found in recent SEC submissions")
    return cik, distinct[:2]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--questions", nargs="+", help="Run selected fixed question IDs")
    parser.add_argument("--concept-mappings", type=Path, help="Reviewed concept mapping records")
    args=parser.parse_args()
    ticker=args.ticker.upper()
    if not re.fullmatch(r"[A-Z0-9.-]+",ticker) or ticker in {".",".."}:
        parser.error("Invalid ticker")
    load_dotenv(ROOT / ".env")
    agent=os.getenv("SEC_USER_AGENT") or os.getenv("EDGAR_USER_AGENT")
    if not agent:
        raise ValueError("SEC_USER_AGENT is required")
    cik,(current,prior)=find_filings(ticker,agent)
    stem=current["primaryDocument"][:-4]
    output=args.output or (ROOT/"runs"/f"{ticker}-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}")
    command=[sys.executable,str(ROOT/"scripts/run_s3_graph.py"),
             "--ticker",ticker,"--cik",str(cik),"--accession",current["accessionNumber"],
             "--stem",stem,"--filed",current["filingDate"],"--current",current["reportDate"],
             "--prior",prior["reportDate"],"--output",str(output)]
    if args.questions:
        command.extend(["--questions",*args.questions])
    if args.concept_mappings:
        command.extend(["--concept-mappings",str(args.concept_mappings.resolve())])
    print("Selected 10-K", current["accessionNumber"], current["reportDate"],
          "prior", prior["reportDate"], flush=True)
    result=subprocess.run(command,cwd=ROOT,check=False)
    if result.returncode:
        if output.exists() and not (output/"report.md").exists():
            (output/"report.md").write_text(
                f"# Financial analysis — {ticker}\n\nExecution failed (exit {result.returncode}). "
                "Review the saved files and terminal output. Analysis is incomplete.\n",encoding="utf8")
        raise SystemExit(result.returncode)
    print("Report:", output/"report.md", flush=True)

if __name__=="__main__":
    main()
