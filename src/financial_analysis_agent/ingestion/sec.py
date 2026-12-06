"""Read annual facts from the SEC public XBRL API."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

CONCEPTS = {
    "revenue": "Revenues",
    "operating_income": "OperatingIncomeLoss",
    "net_income": "NetIncomeLoss",
    "operating_cash_flow": "NetCashProvidedByUsedInOperatingActivities",
    "accounts_receivable": "AccountsReceivableNetCurrent",
    "inventory": "InventoryNet",
    "current_assets": "AssetsCurrent",
    "current_liabilities": "LiabilitiesCurrent",
    "current_long_term_debt": "LongTermDebtCurrent",
    "noncurrent_long_term_debt": "LongTermDebtNoncurrent",
    "interest_expense": "InterestExpense",
}

FLOW_CONCEPTS = {
    "revenue",
    "operating_income",
    "net_income",
    "operating_cash_flow",
    "interest_expense",
}


@dataclass(frozen=True)
class FinancialFact:
    company: str
    ticker: str
    cik: str
    fiscal_year: int
    period_start: str | None
    period_end: str
    name: str
    concept: str
    value: int | float
    unit: str
    accession: str
    filed: str
    source_url: str


@dataclass(frozen=True)
class MissingFact:
    """One unavailable concept for a requested period-end calendar year."""

    fiscal_year: int
    name: str
    concept: str
    reason: str


@dataclass(frozen=True)
class PartialFactsResult:
    """Available selected facts and explicit missing-concept records."""

    ticker: str
    cik: str
    company: str
    facts: tuple[FinancialFact, ...]
    missing: tuple[MissingFact, ...]


def _fetch_json(url: str, user_agent: str) -> dict:
    request = Request(url, headers={"User-Agent": user_agent, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not retrieve SEC data from {url}: {error}") from error


class SecCompanyFactsClient:
    """Resolve a ticker and select comparable annual 10-K facts."""

    def __init__(
        self,
        user_agent: str,
        fetch_json: Callable[[str, str], dict] = _fetch_json,
    ) -> None:
        if not user_agent.strip():
            raise ValueError("Provide a descriptive SEC User-Agent")
        self.user_agent = user_agent
        self.fetch_json = fetch_json

    def resolve_ticker(self, ticker: str) -> tuple[str, str]:
        ticker = ticker.strip().upper()
        if not ticker:
            raise ValueError("ticker must not be empty")
        listings = self.fetch_json(TICKERS_URL, self.user_agent)
        for company in listings.values():
            if company["ticker"].upper() == ticker:
                return f"{company['cik_str']:010d}", company["title"]
        raise ValueError(f"Ticker {ticker!r} was not found in the SEC company list")

    def annual_facts(
        self,
        ticker: str,
        years: tuple[int, ...],
        *,
        filed_on_or_before: str | None = None,
    ) -> list[FinancialFact]:
        """Select eligible annual facts by period-end calendar year and filing cutoff.

        This initial policy includes 10-K/A facts when available and selects
        the latest eligible filing independently for each fact. It does not yet
        resolve fiscal-year labels from SEC filing metadata or reconstruct an
        entire restated filing. A cutoff is recommended for reproducibility.
        """
        partial = self.annual_facts_partial(ticker, years, filed_on_or_before=filed_on_or_before)
        if partial.missing:
            missing = partial.missing[0]
            if missing.reason == "concept_or_usd_unit_missing":
                raise ValueError(f"Missing {missing.concept} in SEC Company Facts")
            raise ValueError(
                f"No annual {missing.concept} fact for fiscal year {missing.fiscal_year}"
            )
        return list(partial.facts)

    def annual_facts_partial(
        self,
        ticker: str,
        years: tuple[int, ...],
        *,
        filed_on_or_before: str | None = None,
    ) -> PartialFactsResult:
        """Return selected facts and missing items; ambiguous records still raise ValueError.

        Years are period-end calendar years, not resolved fiscal-year labels.
        Missing is not zero and does not imply the company did not disclose the fact.
        """
        cik, company = self.resolve_ticker(ticker)
        url = FACTS_URL.format(cik=cik)
        payload = self.fetch_json(url, self.user_agent)
        if int(payload["cik"]) != int(cik):
            raise ValueError("Company Facts CIK does not match ticker lookup")
        try:
            gaap = payload["facts"]["us-gaap"]
        except (KeyError, TypeError) as error:
            raise ValueError("Invalid Company Facts payload: missing us-gaap data") from error

        results = []
        missing = []
        for year in years:
            for name, concept in CONCEPTS.items():
                try:
                    entries = gaap[concept]["units"]["USD"]
                except KeyError:
                    missing.append(MissingFact(year, name, concept, "concept_or_usd_unit_missing"))
                    continue
                candidates = []
                for entry in entries:
                    if entry.get("form") not in ("10-K", "10-K/A") or not entry["end"].startswith(
                        str(year)
                    ):
                        continue
                    if filed_on_or_before and entry["filed"] > filed_on_or_before:
                        continue
                    start = entry.get("start")
                    if name in FLOW_CONCEPTS:
                        if not start:
                            continue
                        days = (date.fromisoformat(entry["end"]) - date.fromisoformat(start)).days
                        if not 330 <= days <= 380:
                            continue
                    elif start:
                        continue
                    candidates.append(entry)
                if not candidates:
                    missing.append(MissingFact(year, name, concept, "no_eligible_annual_fact"))
                    continue
                latest = max(item["filed"] for item in candidates)
                recent = [item for item in candidates if item["filed"] == latest]
                distinct = {
                    (item["end"], item.get("start"), item["val"], item["accn"]) for item in recent
                }
                if len(distinct) != 1:
                    raise ValueError(f"Ambiguous {concept} fact for fiscal year {year}")
                item = recent[0]
                results.append(
                    FinancialFact(
                        company=company,
                        ticker=ticker.strip().upper(),
                        cik=cik,
                        fiscal_year=year,
                        period_start=item.get("start"),
                        period_end=item["end"],
                        name=name,
                        concept=concept,
                        value=item["val"],
                        unit="USD",
                        accession=item["accn"],
                        filed=item["filed"],
                        source_url=url,
                    )
                )
        return PartialFactsResult(
            ticker=ticker.strip().upper(),
            cik=cik,
            company=company,
            facts=tuple(results),
            missing=tuple(missing),
        )
