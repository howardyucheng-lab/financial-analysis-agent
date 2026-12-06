"""Print complete State snapshots for an offline screening example."""

from pprint import pprint

from financial_analysis_agent.agent.graph import build_graph
from financial_analysis_agent.ingestion.sec import FinancialFact, MissingFact, PartialFactsResult


class FakeClient:
    def annual_facts_partial(self, ticker, years, *, filed_on_or_before):
        previous_year, current_year = years
        revenue = FinancialFact(
            company="Synthetic example",
            ticker=ticker,
            cik="0000829224",
            fiscal_year=current_year,
            period_start="2024-09-30",
            period_end="2025-09-28",
            name="revenue",
            concept="Revenues",
            value=100,
            unit="USD",
            accession="synthetic-filing",
            filed=filed_on_or_before,
            source_url="https://example.com/synthetic-filing",
        )
        gap = MissingFact(
            fiscal_year=previous_year,
            name="operating_cash_flow",
            concept="NetCashProvidedByUsedInOperatingActivities",
            reason="Synthetic missing fact",
        )
        return PartialFactsResult(
            ticker=ticker,
            cik=revenue.cik,
            company=revenue.company,
            facts=(revenue,),
            missing=(gap,),
        )


def main():
    request = {
        "ticker": " sbux ",
        "previous_year": 2024,
        "current_year": 2025,
        "analysis_goal": "earnings_quality",
        "filed_on_or_before": "2025-11-14",
    }
    graph = build_graph(FakeClient())
    stages = ("Input", "check_scope", "import_financial_data", "check_data", "screen_financial_data")
    for stage, state in zip(stages, graph.stream(request, stream_mode="values"), strict=True):
        print(f"\n{stage} | {len(state)} fields")
        pprint(state, sort_dicts=False, width=110)


if __name__ == "__main__":
    main()
