import pytest

from financial_analysis_agent.ingestion.sec import (
    CONCEPTS,
    FACTS_URL,
    FLOW_CONCEPTS,
    TICKERS_URL,
    SecCompanyFactsClient,
)


def fake_fetch(url: str, user_agent: str) -> dict:
    assert user_agent == "PortfolioResearch example@example.com"
    if url == TICKERS_URL:
        return {"0": {"ticker": "SBUX", "cik_str": 829224, "title": "Starbucks"}}
    assert url == FACTS_URL.format(cik="0000829224")
    concepts = {}
    for name, concept in CONCEPTS.items():
        concepts[concept] = {
            "units": {
                "USD": [
                    {
                        "start": "2024-09-30" if name in FLOW_CONCEPTS else None,
                        "end": "2025-09-28",
                        "form": "10-K",
                        "filed": "2025-11-14",
                        "val": 20,
                        "accn": "0000829224-25-000114",
                    },
                    {
                        "start": "2025-06-30",
                        "end": "2025-09-28",
                        "form": "10-K",
                        "filed": "2025-11-14",
                        "val": 99,
                        "accn": "0000829224-25-000114",
                    },
                ]
            }
        }
    return {"cik": 829224, "facts": {"us-gaap": concepts}}


def test_selects_annual_not_quarterly_comparative() -> None:
    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fake_fetch)
    facts = client.annual_facts("sbux", (2025,))
    assert len(facts) == len(CONCEPTS)
    assert all(fact.value == 20 for fact in facts)
    assert facts[0].cik == "0000829224"
    assert facts[0].accession == "0000829224-25-000114"


def test_missing_year_fails_clearly() -> None:
    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fake_fetch)
    with pytest.raises(ValueError, match="No annual"):
        client.annual_facts("SBUX", (2023,))


def test_unknown_ticker_fails_clearly() -> None:
    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fake_fetch)
    with pytest.raises(ValueError, match="was not found"):
        client.annual_facts("UNKNOWN", (2025,))


def test_amendment_respects_filing_cutoff() -> None:
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            entries = data["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
            amended = dict(
                entries[0], form="10-K/A", filed="2026-02-01", val=25, accn="0000829224-26-000001"
            )
            entries.append(amended)
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    early = client.annual_facts("SBUX", (2025,), filed_on_or_before="2025-12-31")
    later = client.annual_facts("SBUX", (2025,), filed_on_or_before="2026-12-31")
    assert early[0].value == 20
    assert later[0].value == 25
    assert later[0].accession == "0000829224-26-000001"


def test_flow_without_start_is_not_accepted() -> None:
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            entries = data["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
            entries[0]["start"] = None
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    with pytest.raises(ValueError, match="No annual Revenues"):
        client.annual_facts("SBUX", (2025,))


def test_balance_with_start_is_not_accepted() -> None:
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            entries = data["facts"]["us-gaap"]["InventoryNet"]["units"]["USD"]
            entries[0]["start"] = "2024-09-30"
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    with pytest.raises(ValueError, match="No annual InventoryNet"):
        client.annual_facts("SBUX", (2025,))


def test_same_day_distinct_filings_are_not_silently_chosen() -> None:
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            entries = data["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
            entries.append(dict(entries[0], accn="another-filing"))
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    with pytest.raises(ValueError, match="Ambiguous Revenues"):
        client.annual_facts("SBUX", (2025,))


def test_partial_missing_concept_preserves_other_facts():
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            del data["facts"]["us-gaap"]["InventoryNet"]
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    result = client.annual_facts_partial("SBUX", (2025,))
    assert len(result.facts) == len(CONCEPTS) - 1
    assert [(x.fiscal_year, x.name, x.reason) for x in result.missing] == [
        (2025, "inventory", "concept_or_usd_unit_missing")
    ]
    with pytest.raises(ValueError, match="Missing InventoryNet"):
        client.annual_facts("SBUX", (2025,))


def test_partial_missing_year_preserves_available_year():
    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fake_fetch)
    result = client.annual_facts_partial("SBUX", (2024, 2025))
    assert len(result.facts) == len(CONCEPTS)
    assert len(result.missing) == len(CONCEPTS)
    assert all(
        x.fiscal_year == 2024 and x.reason == "no_eligible_annual_fact" for x in result.missing
    )


def test_partial_still_rejects_ambiguous_data():
    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            entries = data["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
            entries.append(dict(entries[0], accn="another-filing"))
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    with pytest.raises(ValueError, match="Ambiguous Revenues"):
        client.annual_facts_partial("SBUX", (2025,))


def test_partial_missing_fact_reaches_screening():
    from financial_analysis_agent.tools.screening import screen_financial_facts

    def fetch(url, user_agent):
        data = fake_fetch(url, user_agent)
        if url != TICKERS_URL:
            for name, concept in CONCEPTS.items():
                if name == "operating_cash_flow":
                    continue
                entry = data["facts"]["us-gaap"][concept]["units"]["USD"][0]
                prior = dict(
                    entry, end="2024-09-29", start="2023-10-02" if name in FLOW_CONCEPTS else None
                )
                data["facts"]["us-gaap"][concept]["units"]["USD"].append(prior)
        return data

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    partial = client.annual_facts_partial("SBUX", (2024, 2025))
    assert [(x.fiscal_year, x.name) for x in partial.missing] == [(2024, "operating_cash_flow")]
    result = screen_financial_facts(partial.facts, "SBUX", 2024, 2025)
    by_name = {x["name"]: x for x in result["signals"]}
    for name in (
        "cash_conversion_deterioration",
        "income_cash_flow_divergence",
        "cash_flow_debt_deterioration",
    ):
        assert by_name[name]["status"] == "unavailable"
        assert "2024:operating_cash_flow" in by_name[name]["missing"]
    assert by_name["weak_cash_conversion"]["status"] != "unavailable"


def test_partial_rejects_malformed_payload():
    def fetch(url, user_agent):
        return fake_fetch(url, user_agent) if url == TICKERS_URL else {"cik": 829224}

    client = SecCompanyFactsClient("PortfolioResearch example@example.com", fetch)
    with pytest.raises(ValueError, match="Invalid Company Facts payload"):
        client.annual_facts_partial("SBUX", (2025,))
