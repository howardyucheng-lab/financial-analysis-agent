"""Annual filing choice for Live Analysis: the latest 10-K or one for a specific fiscal year.

The latest filing keeps the unchanged one-click entry (scripts/run_s3_one_click.py). A specific
year uses the engine's own entry for specified filings (scripts/run_s3_graph.py, the same command
the one-click builds), so screening, question selection and the spending gate are unchanged.

Filing list rule: the one-click's find_filings (10-K, report date present, .htm primary document,
one row per report date, newest first); the comparison filing is the next older one, exactly as
the one-click pairs the latest two. SEC metadata only (free); no model call.

Offline tests: S3_SEC_FIXTURE names a JSON file {"company_tickers": {...}, "submissions":
{"<cik>": {...}}} used instead of the SEC.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
LATEST = "latest"


class FilingError(Exception):
    pass


@dataclass(frozen=True)
class Filing:
    accession: str
    report_date: str
    filing_date: str
    primary_document: str

    @property
    def stem(self) -> str:
        return self.primary_document[:-4]

    def label(self) -> str:
        return f"Year ended {self.report_date} · filed {self.filing_date} · {self.accession}"


@dataclass(frozen=True)
class FilingPlan:
    ticker: str
    cik: int
    company: str
    current: Filing
    prior: Filing

    def graph_args(self) -> list[str]:
        """Arguments of scripts/run_s3_graph.py, built as the one-click builds them."""
        return [
            "--ticker", self.ticker, "--cik", str(self.cik),
            "--accession", self.current.accession, "--stem", self.current.stem,
            "--filed", self.current.filing_date, "--current", self.current.report_date,
            "--prior", self.prior.report_date,
        ]  # fmt: skip

    def to_dict(self) -> dict:
        return {
            "mode": "historical",
            "ticker": self.ticker,
            "cik": self.cik,
            "company": self.company,
            "current": asdict(self.current),
            "prior": asdict(self.prior),
        }

    @classmethod
    def from_dict(cls, d: dict) -> FilingPlan:
        return cls(d["ticker"], int(d["cik"]), d["company"], Filing(**d["current"]),
                   Filing(**d["prior"]))  # fmt: skip


def user_agent() -> str:
    agent = os.environ.get("SEC_USER_AGENT") or os.environ.get("EDGAR_USER_AGENT")
    if not agent:
        try:
            from dotenv import dotenv_values

            values = dotenv_values(ROOT / ".env")
            agent = values.get("SEC_USER_AGENT") or values.get("EDGAR_USER_AGENT")
        except ImportError:
            agent = None
    if not agent:
        raise FilingError(["SEC_USER_AGENT is not configured (.env), so the SEC cannot be read."])
    return agent


def _fixture() -> dict | None:
    path = os.environ.get("S3_SEC_FIXTURE")
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else None


def _get(url: str) -> dict:
    with urlopen(Request(url, headers={"User-Agent": user_agent()}), timeout=40) as r:
        return json.load(r)


def company(ticker: str) -> tuple[int, str, dict]:
    """CIK, SEC company name and the submissions document for a ticker."""
    fixture = _fixture()
    tickers = fixture["company_tickers"] if fixture else _get(TICKERS_URL)
    matches = [r for r in tickers.values() if str(r.get("ticker", "")).upper() == ticker]
    if len(matches) != 1:
        raise FilingError([f"{ticker} is missing or ambiguous in the SEC company list."])
    cik = int(matches[0]["cik_str"])
    subs = fixture["submissions"][str(cik)] if fixture else _get(SUBMISSIONS_URL.format(cik=cik))
    return cik, str(matches[0].get("title") or subs.get("name") or ticker), subs


def annual_filings(submissions: dict) -> list[Filing]:
    recent = submissions["filings"]["recent"]
    rows = []
    for i, kind in enumerate(recent["form"]):
        doc = recent["primaryDocument"][i]
        if kind == "10-K" and recent["reportDate"][i] and doc.lower().endswith(".htm"):
            rows.append(
                Filing(
                    recent["accessionNumber"][i],
                    recent["reportDate"][i],
                    recent["filingDate"][i],
                    doc,
                )  # fmt: skip
            )
    rows.sort(key=lambda f: (f.report_date, f.filing_date), reverse=True)
    distinct: list[Filing] = []
    for f in rows:
        if not any(old.report_date == f.report_date for old in distinct):
            distinct.append(f)
    return distinct


def choices(ticker: str) -> tuple[int, str, list[FilingPlan]]:
    """Every annual filing that has an older one to compare with, newest first."""
    cik, name, subs = company(ticker)
    filings = annual_filings(subs)
    if len(filings) < 2:
        raise FilingError(["Two annual 10-K filings were not found in recent SEC submissions."])
    plans = [FilingPlan(ticker, cik, name, filings[i], filings[i + 1])
             for i in range(len(filings) - 1)]  # fmt: skip
    for plan in plans:
        problems = check_plan(plan)
        if problems:
            raise FilingError(problems)
    return cik, name, plans


ACCESSION = re.compile(r"[0-9]{10}-[0-9]{2}-[0-9]{6}")
STEM = re.compile(r"[a-z0-9-]+")


def check_plan(plan: FilingPlan) -> list[str]:
    """The engine's own argument checks (scripts/run_s3_mvp.py parse_arguments), up front."""
    problems = []
    if not ACCESSION.fullmatch(plan.current.accession):
        problems.append(f"Unexpected accession number {plan.current.accession}.")
    if not STEM.fullmatch(plan.current.stem):
        problems.append(f"Unexpected filing document name {plan.current.primary_document}.")
    if not plan.prior.report_date < plan.current.report_date <= plan.current.filing_date:
        problems.append("The reporting periods are not in order (prior < current <= filed).")
    return problems


def _digits(accession: str) -> str:
    return accession.replace("-", "")


def verify_output(plan: dict, output: Path) -> dict:
    """After a run: the filing and periods the engine actually analysed match the selection."""
    report_path = Path(output) / "composer/investigation-report.json"
    if not report_path.is_file():
        return {"ok": None, "checks": [], "note": "No report, so nothing to check."}
    report = json.loads(report_path.read_text(encoding="utf-8"))
    filing = report.get("filing") or {}
    fiscal = report.get("fiscal_metadata") or {}
    target, prior = fiscal.get("target") or {}, fiscal.get("prior") or {}
    cur, pri = plan["current"], plan["prior"]
    checks = [
        ("Company (ticker)", plan["ticker"], filing.get("ticker")),
        ("10-K accession", cur["accession"], filing.get("accession")),
        ("Period end", cur["report_date"], target.get("period_end")),
        ("Comparison period end", pri["report_date"], prior.get("period_end")),
        (
            "Comparison 10-K accession",
            pri["accession"],
            pri["accession"]
            if _digits(pri["accession"]) in str(prior.get("source_url"))
            else (prior.get("source_url") or "not recorded"),
        ),  # fmt: skip
        ("Fiscal year status (engine)", "verified", target.get("status")),
        ("Comparison fiscal year status (engine)", "verified", prior.get("status")),
    ]
    rows = [{"check": c, "expected": e, "actual": a, "ok": e == a} for c, e, a in checks]
    return {
        "ok": all(r["ok"] for r in rows),
        "checks": rows,
        "fiscal_year": target.get("fiscal_year"),
        "prior_fiscal_year": prior.get("fiscal_year"),
    }
