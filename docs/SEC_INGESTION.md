# SEC data ingestion

The first data adapter retrieves annual US-GAAP facts from SEC Company Facts. It resolves
the ticker through the SEC company list, keeps filing provenance, and raises an error
when a required fact is absent or ambiguous. It does not calculate financial ratios.

A descriptive `User-Agent` must be supplied at run time. The source accession number and filing date
are kept. Annual income statement and cash flow figures must cover about one year; balance sheet
figures are period-end balances.

Example for the confirmed Starbucks evaluation case:

```python
from financial_analysis_agent.ingestion import SecCompanyFactsClient

client = SecCompanyFactsClient("YourProject your-real-contact@example.com")
facts = client.annual_facts("SBUX", (2023, 2024, 2025), filed_on_or_before="2025-11-14")
for fact in facts:
    print(fact.fiscal_year, fact.name, fact.value, fact.unit, fact.accession)
```

Replace the example contact with your own before making SEC requests. The cutoff keeps
the golden case from changing when later filings report comparative values. There are
11 source facts per year; the ten financial ratios are a separate development step.

Current boundary: the concept mapping is for Starbucks and the 2023–2025 case. Other
companies may use different tags or fiscal year ends and require explicit mapping work.

Selection policy: `years` currently means the calendar year of the fact's period end,
not necessarily the company's fiscal-year label. Flow facts must have a roughly annual
start and end; balance facts must be point-in-time. Eligible `10-K` and `10-K/A` facts
are filtered by the requested filing cutoff, and the latest eligible filing is chosen
independently for each fact. This may mix filings and does not reconstruct a complete
restatement; the accession on each fact must be reviewed. If same-day filings conflict,
selection stops rather than guessing. A missing required concept currently stops the
import. Alternatively, `annual_facts_partial` returns `PartialFactsResult` with `.facts`
and `.missing`. Each missing item includes year, project concept name, SEC concept, and
reason. Pass `.facts` to `screen_financial_facts`; affected signals become `unavailable`.
The missing reason distinguishes missing concept/USD unit from no eligible annual fact;
it does not prove the company did not disclose the information. Ambiguous facts and
network or malformed-payload errors still stop processing. No fiscal-year mapping or
complete restatement reconstruction is implied.
