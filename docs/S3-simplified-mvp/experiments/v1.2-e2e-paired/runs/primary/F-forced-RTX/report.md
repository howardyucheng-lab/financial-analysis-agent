# Financial analysis — RTX

- Filing: [0000101829-26-000006](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm)
- Filing date: 2026-02-06
- Periods: 2024-12-31 (FY 2024, verified) → 2025-12-31 (FY 2025, verified)
- This is a human-review aid. Figures and interpretations require analyst review.

## Financial signals

Signal screening uses Company Facts selected from the same filing and exact period ends, matched to original consolidated iXBRL facts.

NetIncomeLoss represents income attributable to the parent. The cash flow reconciliation may start with consolidated ProfitLoss including noncontrolling interests; the two are presented separately.

- **operating_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.08097797815155193, 'current_margin': 0.10496258591695541, 'margin_change': 0.02398460776540348}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **net_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.059129530084966186, 'current_margin': 0.07597936864440256, 'margin_change': 0.016849838559436378}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **revenue_profit_divergence** — not_triggered
  Calculation details: {'previous_revenue': 80738000000, 'previous_operating_income': 6538000000, 'previous_net_income': 4774000000, 'current_revenue': 88603000000, 'current_operating_income': 9300000000, 'current_net_income': 6732000000}
  Screening rule: {'operator': 'directional', 'description': 'revenue rises and operating income or net income falls'}
- **weak_cash_conversion** — not_triggered
  Calculation details: {'current_ratio': 1.5696672608437314}
  Screening rule: {'operator': 'lt', 'threshold': 0.8, 'unit': 'ratio'}
- **cash_conversion_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 1.4995810640971932, 'current_ratio': 1.5696672608437314, 'ratio_change': 0.07008619674653827}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'ratio_change'}
- **income_cash_flow_divergence** — not_triggered
  Calculation details: {'previous_income': 4774000000, 'current_income': 6732000000, 'previous_cash': 7159000000, 'current_cash': 10567000000}
  Screening rule: {'operator': 'directional', 'description': 'net income rises and operating cash flow falls'}
- **receivables_outgrow_revenue** — unavailable
  Calculation details: {'balance_growth': None, 'revenue_growth': 0.09741385716762863, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:accounts_receivable', '2025:accounts_receivable']
- **inventory_outgrows_revenue** — unavailable
  Calculation details: {'balance_growth': None, 'revenue_growth': 0.09741385716762863, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:inventory', '2025:inventory']
- **low_current_ratio** — unavailable
  Calculation details: {'current_ratio': None}
  Screening rule: {'operator': 'lt', 'threshold': 1.0, 'unit': 'ratio'}
  missing facts
  Missing: ['2025:current_assets', '2025:current_liabilities']
- **current_ratio_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'ratio_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.15, 'unit': 'ratio_change'}
  missing facts
  Missing: ['2024:current_assets', '2024:current_liabilities', '2025:current_assets', '2025:current_liabilities']
- **low_interest_coverage** — unavailable
  Calculation details: {'current_ratio': None}
  Screening rule: {'operator': 'lt', 'threshold': 3.0, 'unit': 'ratio'}
  missing facts
  Missing: ['2025:interest_expense']
- **interest_coverage_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'relative_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'relative_change'}
  missing facts
  Missing: ['2024:interest_expense', '2025:interest_expense']
- **cash_flow_debt_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'relative_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.2, 'unit': 'relative_change'}
  missing facts
  Missing: ['2024:current_long_term_debt', '2024:noncurrent_long_term_debt', '2025:current_long_term_debt', '2025:noncurrent_long_term_debt']

- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2024 | AccountsReceivableNetCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2024 | LongTermDebtCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: noncurrent_long_term_debt | FY 2024 | LongTermDebtNoncurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2025 | AccountsReceivableNetCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2025 | LongTermDebtCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: noncurrent_long_term_debt | FY 2025 | LongTermDebtNoncurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: interest_expense | FY 2025 | InterestExpense | no_eligible_annual_fact
- **Data diagnostic — concept_mismatch**: inventory | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: inventory | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: inventory | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_assets | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: current_assets | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: current_assets | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_liabilities | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: current_liabilities | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: current_liabilities | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: inventory | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: inventory | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: inventory | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_assets | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: current_assets | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: current_assets | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_liabilities | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: current_liabilities | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: current_liabilities | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2024-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: noncurrent_long_term_debt | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: noncurrent_long_term_debt | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: noncurrent_long_term_debt | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: noncurrent_long_term_debt | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: interest_expense | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: interest_expense | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: interest_expense | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.

## Investigation questions

### Q_INT_001 — Q_INT_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — Verified interest_expense for 2024-12-31 is missing or ambiguous.
- R2: **partial** — Prior-period-only disclosures were excluded from this requirement. The evidence retrieved so far is insufficient to fully confirm this requirement.
- Finding: Management said interest expense, net decreased by $0.1 billion in fiscal year 2025 compared with fiscal year 2024, primarily due to debt repayments in 2025.
  - [0000101829-26-000006-live-p0311](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm) — Interest expense, net decreased $0.1 billion in 2025 compared to 2024, primarily driven by debt repayments in 2025.
    - Support: direct; limitation: Scope: interest_expense_net
- **Unconfirmed (data_unavailable)**: Verified interest_expense for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: Prior-period-only disclosures were excluded from this requirement. The evidence retrieved so far is insufficient to fully confirm this requirement.

### Q_INV_001 — Q_INV_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — inventory: expected one source row, found 0
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.
- **Unconfirmed (data_unavailable)**: inventory: expected one source row, found 0
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.

### Q_NET_001 — Q_NET_001

- Execution: completed
- Triggered by: fixed mode
- Net income attributable to parent: 4774000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-108)
- Net income attributable to parent: 6732000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-107)
- Net income attributable to parent change: 1958000000 USD | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-108) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-107)
- Net income attributable to parent change rate: 41.01382488479262672811059908 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-108) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-107)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.

### Q_OCF_001 — Q_OCF_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0000101829-26-000006-live-p0422](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm) | Section: Item 7. MD&A → SEGMENT REVIEW → Cash Flow - Operating Activities
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: The $3.4 billion increase in cash flows provided by operating activities in 2025 compared to 2024 was primarily driven by higher net income after adjustments to reconcile to net cash provided by operating activities driven by our segment performance, an increase in accounts payable and accrued liabilities due to the timing of collaborator payables, and the benefit of lower inventory growth. These increases were partially offset by an increase in accounts receivable due to higher volume and timing of collections.
  - [0000101829-26-000006-live-p0423](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm) | Section: Item 7. MD&A → SEGMENT REVIEW → Cash Flow - Operating Activities
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Factoring activity resulted in a $0.1 billion decrease in cash provided by operating activities in 2025 compared to 2024.
    - Retrieved passage: The Company enters into various factoring agreements with third-party financial institutions to sell certain of its receivables, primarily related to customer facilitated programs. The activity pursuant to these agreements is generally dependent on underlying delivery volumes within our commercial OEM programs. Factoring activity resulted in a $0.1 billion decrease in cash provided by operating activities in 2025 compared to 2024.
- Net cash flows provided by operating activities: 10567000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-294)
- Net cash flows provided by operating activities: 7159000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-295)
- Net cash flows provided by operating activities YoY: 47.60441402430507054057829306 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-295) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-294)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.

### Q_OPI_001 — Q_OPI_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0000101829-26-000006-live-p0305](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm) | Section: Item 7. MD&A → RESULTS OF OPERATIONS
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: The increase in Operating profit of $2.8 billion in 2025 compared to 2024 was primarily driven by an increase in the organic operating performance of our segments of $1.5 billion, a $0.2 billion gain on sale of the actuation and flight control business in 2025, and a $0.1 billion gain on sale of the Simmonds Precision Products business in the fourth quarter of 2025. The increase in Operating profit in 2025 compared to 2024 also benefited from the absence of 2024 charges, including a $0.9 billion charge related to the Resolution of Certain Legal Matters, a $0.6 billion charge related to the Raytheon Contract Termination, and charges of $0.2 billion at Collins as a result of initiating alternative titanium sources. These increases were partially offset by the absence of prior year benefits including a $0.4 billion gain on sale of the CIS business, net of transaction and other related costs and a $0.2 billion benefit from a tax related indemnity receivable.
- Operating income: 6538000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84)
- Operating income: 9300000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83)
- Operating income change: 2762000000 USD | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83)
- Operating income change rate: 42.24533496482104619149587030 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.

### Q_OPM_001 — Q_OPM_001

- Execution: completed
- Triggered by: fixed mode
- Total net sales: 88603000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62)
- Total net sales: 80738000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63)
- Total net sales YoY: 9.741385716762862592583417969 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62)
- Operating profit: 9300000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83)
- Operating profit: 6538000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84)
- Operating margin: 8.097797815155193341425351136 % | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84)
- Operating margin: 10.49625859169554078304346354 % | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83)
- Operating margin change: 2.398460776540347441618112404 percentage points | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-83) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-84)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.

### Q_REV_001 — Q_REV_001

- Execution: completed
- Triggered by: fixed mode
- Total net sales: 88603000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62)
- Total net sales: 80738000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63)
- Total net sales YoY: 9.741385716762862592583417969 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-63) [source](https://www.sec.gov/Archives/edgar/data/101829/000010182926000006/rtx-20251231.htm#f-62)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.

## Execution and limits

- Estimated API cost: USD 0.102643. Model input/output: 32015/9468 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
