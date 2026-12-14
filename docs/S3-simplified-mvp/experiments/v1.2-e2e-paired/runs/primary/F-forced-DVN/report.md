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

### Q_INT_001 — Q_INT_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — Verified interest_expense for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of the interest expense change and retain its stated drivers.
- **Unconfirmed (data_unavailable)**: Verified interest_expense for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of the interest expense change and retain its stated drivers.

### Q_INV_001 — Q_INV_001

- Execution: completed
- Triggered by: fixed mode
- Inventory: 336000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_10d8a68c-4167-406e-9c6e-cd664ae551f6)
- Inventory: 294000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_dea56de5-aeae-4792-bbb0-f410314a9b01)
- Inventory YoY: 14.28571428571428571428571429 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_dea56de5-aeae-4792-bbb0-f410314a9b01) [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_10d8a68c-4167-406e-9c6e-cd664ae551f6)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.

### Q_NET_001 — Q_NET_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0001193125-26-056485-live-p0287](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm) | Section: Item 7. MD&A → Production Volumes
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: From 2024 to 2025, the change in volumes contributed to a $1.4 billion increase in earnings. Volumes increased primarily due to the Grayson Mill acquisition in the Rockies, which closed in the third quarter of 2024, as well as new well activity in the Delaware Basin.
- R1: **unsupported** — Verified net_income for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation that directly addresses net income change and preserve accounting scope.
- **Unconfirmed (data_unavailable)**: Verified net_income for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation that directly addresses net income change and preserve accounting scope.

### Q_OCF_001 — Q_OCF_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0001193125-26-056485-live-p0281](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm) | Section: Item 7. MD&A → Business and Industry Outlook
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: We generated $6.7 billion of operating cash flow in 2025, demonstrating resilience despite lower oil prices through higher production volumes and lower taxes.
    - Retrieved passage: In 2025, Devon marked its 54th anniversary in the oil and gas business and its 37th year as a public company. We generated $6.7 billion of operating cash flow in 2025, demonstrating resilience despite lower oil prices through higher production volumes and lower taxes. In April 2025, we announced our business optimization plan targeting $1.0 billion in annual pre-tax free cash flow improvements by the end of 2026 through enhanced capital efficiency, production optimization, commercial improvements and corporate cost reductions. We achieved approximately 85% of these improvements through 2025, with the remainder to be realized by year-end 2026.
- Net cash from operating activities: 6711000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_8ea8ea0c-11c9-477f-9460-1116e365c4b7)
- Net cash from operating activities: 6600000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_864ab40a-4f86-480f-9e45-b5b2dfaf5c08)
- Net cash from operating activities YoY: 1.681818181818181818181818182 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_864ab40a-4f86-480f-9e45-b5b2dfaf5c08) [source](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm#F_8ea8ea0c-11c9-477f-9460-1116e365c4b7)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.

### Q_OPI_001 — Q_OPI_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — Verified operating_income for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.
- **Unconfirmed (data_unavailable)**: Verified operating_income for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.

### Q_OPM_001 — Q_OPM_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — revenue: expected one source row, found 0; operating_income: expected one source row, found 0
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.
- **Unconfirmed (data_unavailable)**: revenue: expected one source row, found 0; operating_income: expected one source row, found 0
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.

### Q_REV_001 — Q_REV_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — revenue: expected one source row, found 0
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- **Unconfirmed (data_unavailable)**: revenue: expected one source row, found 0
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.

## Execution and limits

- Estimated API cost: USD 0.049396. Model input/output: 19936/5255 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
