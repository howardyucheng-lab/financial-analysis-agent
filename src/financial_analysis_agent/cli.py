"""Simple terminal view of imported SEC financial facts."""

import argparse
import os

from financial_analysis_agent.ingestion import SecCompanyFactsClient


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect annual SEC financial facts")
    subcommands = parser.add_subparsers(dest="command", required=True)
    fetch = subcommands.add_parser("fetch", help="fetch annual facts for a US stock ticker")
    fetch.add_argument("ticker", help="US stock ticker, for example SBUX")
    fetch.add_argument("--years", type=int, nargs="+", default=[2023, 2024, 2025])
    fetch.add_argument("--filed-before", default=None, help="optional historical filing cutoff")
    args = parser.parse_args(argv)

    user_agent = os.environ.get("SEC_USER_AGENT", "FinancialAnalysisAgent/0.1 portfolio research")
    client = SecCompanyFactsClient(user_agent)
    try:
        facts = client.annual_facts(
            args.ticker,
            tuple(args.years),
            filed_on_or_before=args.filed_before,
        )
    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"Data import failed: {error}\n")

    first = facts[0]
    print(f"{first.company} ({first.ticker}) | CIK {first.cik}")
    print(f"SEC Company Facts | {len(facts)} facts")
    current_year = None
    for fact in facts:
        if fact.fiscal_year != current_year:
            current_year = fact.fiscal_year
            print(f"\nFiscal year {current_year} (ended {fact.period_end})")
        print(f"  {fact.name:<28} {fact.value:>16,} {fact.unit}  {fact.accession}")
    return 0
