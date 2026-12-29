# Financial analysis — DVN

- Filing: [0001193125-26-056485](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm)
- Filing date: 2026-02-18
- Periods: 2024-12-31 (FY 2024, verified) → 2025-12-31 (FY 2025, verified)
- This is a human-review aid. Figures and interpretations require analyst review.

## Financial signals

Signal screening uses Company Facts selected from the same filing and exact period ends, matched to original consolidated iXBRL facts.

- **operating_margin_deterioration** — unavailable
  Calculation details: {'previous_margin': None, 'current_margin': None, 'margin_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
  Missing: ['2024:revenue', '2025:revenue', '2024:operating_income', '2025:operating_income']
- **net_margin_deterioration** — unavailable
  Calculation details: {'previous_margin': None, 'current_margin': None, 'margin_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
  Missing: ['2024:revenue', '2025:revenue', '2024:net_income', '2025:net_income']
- **revenue_profit_divergence** — unavailable
  Calculation details: {'previous_revenue': None, 'previous_operating_income': None, 'previous_net_income': None, 'current_revenue': None, 'current_operating_income': None, 'current_net_income': None}
  Screening rule: {'operator': 'directional', 'description': 'revenue rises and operating income or net income falls'}
  Missing: ['2024:revenue', '2025:revenue', '2024:operating_income', '2025:operating_income', '2024:net_income', '2025:net_income']
- **weak_cash_conversion** — unavailable
  Calculation details: {'current_ratio': None}
  Screening rule: {'operator': 'lt', 'threshold': 0.8, 'unit': 'ratio'}
  missing facts
  Missing: ['2025:net_income']
- **cash_conversion_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'ratio_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'ratio_change'}
  missing facts
  Missing: ['2024:net_income', '2025:net_income']
- **income_cash_flow_divergence** — unavailable
  Calculation details: {'previous_income': None, 'current_income': None, 'previous_cash': 6600000000, 'current_cash': 6711000000}
  Screening rule: {'operator': 'directional', 'description': 'net income rises and operating cash flow falls'}
  missing facts
  Missing: ['2024:net_income', '2025:net_income']
- **receivables_outgrow_revenue** — unavailable
  Calculation details: {'balance_growth': -0.09127789046653144, 'revenue_growth': None, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:revenue', '2025:revenue']
- **inventory_outgrows_revenue** — unavailable
  Calculation details: {'balance_growth': 0.14285714285714285, 'revenue_growth': None, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:revenue', '2025:revenue']
- **low_current_ratio** — triggered
  Calculation details: {'current_ratio': 0.9804209495839452}
  Screening rule: {'operator': 'lt', 'threshold': 1.0, 'unit': 'ratio'}
  - current_assets: 4006000000 USD | 2025-12-31 | [Company Facts](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_dbd34634-f114-4f14-a428-8c382eac2f01)
  - current_liabilities: 4086000000 USD | 2025-12-31 | [Company Facts](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_e3e3654a-39c5-4604-aec6-5b084ad6ef50)
- **current_ratio_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 1.0356603203384709, 'current_ratio': 0.9804209495839452, 'ratio_change': -0.055239370754525674}
  Screening rule: {'operator': 'lte', 'threshold': -0.15, 'unit': 'ratio_change'}
- **low_interest_coverage** — unavailable
  Calculation details: {'current_ratio': None}
  Screening rule: {'operator': 'lt', 'threshold': 3.0, 'unit': 'ratio'}
  missing facts
  Missing: ['2025:operating_income', '2025:interest_expense']
- **interest_coverage_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'relative_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'relative_change'}
  missing facts
  Missing: ['2024:operating_income', '2024:interest_expense', '2025:operating_income', '2025:interest_expense']
- **cash_flow_debt_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'relative_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.2, 'unit': 'relative_change'}
  missing facts
  Missing: ['2024:current_long_term_debt', '2025:current_long_term_debt']

- **Data diagnostic — data_unavailable**: operating_income | FY 2024 | OperatingIncomeLoss | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: interest_expense | FY 2024 | InterestExpense | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: operating_income | FY 2025 | OperatingIncomeLoss | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: interest_expense | FY 2025 | InterestExpense | no_eligible_annual_fact
- **Data diagnostic — concept_mismatch**: revenue | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: revenue | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: revenue | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: net_income | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: net_income | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: net_income | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_long_term_debt | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — concept_mismatch**: revenue | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: revenue | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: revenue | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: net_income | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: net_income | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: net_income | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: current_long_term_debt | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — concept_not_found**: operating_income | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: operating_income | 2024-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: operating_income | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: interest_expense | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: interest_expense | 2024-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: interest_expense | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: operating_income | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: operating_income | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: operating_income | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: interest_expense | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: interest_expense | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: interest_expense | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Concept pending human approval**: current_long_term_debt | 2024-12-31 | LongTermDebtCurrent → us-gaap:ShortTermBorrowings | [original statement](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_b57c2691-bb2a-4d48-9eee-c50ed9e6a71f)
- **Concept pending human approval**: current_long_term_debt | 2025-12-31 | LongTermDebtCurrent → us-gaap:ShortTermBorrowings | [original statement](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_11754eb8-6fc8-4edf-b59c-6b0dd280b630)

## Investigation questions

### Q_CA_001 — What were the main components of current assets at the reporting date?

- Execution: completed
- Triggered by: low_current_ratio
- Cash, cash equivalents and restricted cash: 1434000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_8381d0d3-7185-4b0e-9be6-f12c9a01c16c)
- Accounts receivable: 1792000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_7ccea372-2b97-4003-8359-35b41b0d660c)
- Inventory: 336000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_10d8a68c-4167-406e-9c6e-cd664ae551f6)
- Other current assets: 444000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_0da88c3a-c998-4f80-8f79-aabc4c3bc4e7)
- Total current assets: 4006000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_dbd34634-f114-4f14-a428-8c382eac2f01)
- R1: **supported** — Verified original financial rows.
- R2: **supported** — Original consolidated balance-sheet rows and reporting date verified.

### Q_CL_001 — What were the main components of current liabilities at the reporting date?

- Execution: completed
- Triggered by: low_current_ratio
- Accounts payable: 790000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_315c9a23-2c70-42de-874d-809feda1b10a)
- Revenues and royalties payable: 1491000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_95fd60af-8097-43ca-b2e8-f55de15fcf70)
- Short-term debt: 998000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_11754eb8-6fc8-4edf-b59c-6b0dd280b630)
- Other current liabilities: 807000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_519009eb-bac1-4318-ab0a-d7fcece3a73b)
- Total current liabilities: 4086000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_e3e3654a-39c5-4604-aec6-5b084ad6ef50)
- R1: **supported** — Verified original financial rows.
- R2: **supported** — Original consolidated balance-sheet rows and reporting date verified.

## Execution and limits

- Estimated API cost: USD 0.000001. Model input/output: 0/0 tokens; embedding: 72 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
