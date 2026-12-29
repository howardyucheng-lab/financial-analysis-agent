# Financial analysis — CF

- Filing: [0001324404-26-000007](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm)
- Filing date: 2026-02-25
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
  Calculation details: {'previous_income': None, 'current_income': None, 'previous_cash': 2271000000, 'current_cash': 2752000000}
  Screening rule: {'operator': 'directional', 'description': 'net income rises and operating cash flow falls'}
  missing facts
  Missing: ['2024:net_income', '2025:net_income']
- **receivables_outgrow_revenue** — unavailable
  Calculation details: {'balance_growth': None, 'revenue_growth': None, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:accounts_receivable', '2025:accounts_receivable', '2024:revenue', '2025:revenue']
- **inventory_outgrows_revenue** — unavailable
  Calculation details: {'balance_growth': 0.2197452229299363, 'revenue_growth': None, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:revenue', '2025:revenue']
- **low_current_ratio** — not_triggered
  Calculation details: {'current_ratio': 3.3652762119503947}
  Screening rule: {'operator': 'lt', 'threshold': 1.0, 'unit': 'ratio'}
- **current_ratio_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 3.0806845965770173, 'current_ratio': 3.3652762119503947, 'ratio_change': 0.2845916153733774}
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

- **Data diagnostic — data_unavailable**: net_income | FY 2024 | NetIncomeLoss | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2024 | AccountsReceivableNetCurrent | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2024 | LongTermDebtCurrent | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: net_income | FY 2025 | NetIncomeLoss | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2025 | AccountsReceivableNetCurrent | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2025 | LongTermDebtCurrent | no_eligible_annual_fact
- **Data diagnostic — concept_mismatch**: revenue | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: revenue | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: revenue | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: operating_income | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: operating_income | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: operating_income | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: interest_expense | 2024-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: interest_expense | 2024-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: interest_expense | 2024-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: revenue | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: revenue | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: revenue | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: operating_income | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: operating_income | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: operating_income | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: interest_expense | 2025-12-31 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: interest_expense | 2025-12-31 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: interest_expense | 2025-12-31 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_not_found**: net_income | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: net_income | 2024-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: net_income | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2024-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2024-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2024-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: net_income | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: net_income | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: net_income | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2025-12-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2025-12-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2025-12-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.

## Investigation questions

### Q_INT_001 — Q_INT_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0001324404-26-000007-live-p0430](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) | Section: Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Interest expense was $155 million in 2025 compared to $121 million in 2024. The increase of $34 million was due primarily to a $36 million reduction in interest expense recognized in 2024 that did not recur in 2025 related to discretionary interest relief on Canadian tax matters. This is further described above under “Items Affecting Comparability of Results—Canada Revenue Agency Competent Authority Matter.” In addition, higher interest expense in 2025 reflects the higher outstanding principal balance of senior notes outstanding for the one-month period between the issuance of the 2035 Notes in November 2025 and the redemption of the 2026 Notes in December 2025.
- R1: **unsupported** — Verified interest_expense for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of the interest expense change and retain its stated drivers.
- **Unconfirmed (data_unavailable)**: Verified interest_expense for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of the interest expense change and retain its stated drivers.

### Q_INV_001 — Q_INV_001

- Execution: completed
- Triggered by: fixed mode
- Inventories: 383000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-149)
- Inventories: 314000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-150)
- Inventories YoY: 21.97452229299363057324840764 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-150) [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-149)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.

### Q_NET_001 — Q_NET_001

- Execution: completed
- Triggered by: fixed mode
- R1: **unsupported** — Verified net_income for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.
- **Unconfirmed (data_unavailable)**: Verified net_income for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.

### Q_OCF_001 — Q_OCF_001

- Execution: completed
- Triggered by: fixed mode
- Net cash provided by operating activities: 2752000000 USD | 2025-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-417)
- Net cash provided by operating activities: 2271000000 USD | 2024-12-31 | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-418)
- Net cash provided by operating activities YoY: 21.18009687362395420519594892 % | ['2024-12-31', '2025-12-31'] | [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-418) [source](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm#f-417)
- R1: **supported** — Verified original financial rows.
- R2: **supported** — Management explains the operating cash flow increase and identifies the primary driver and offsets.
- Finding: Management said net cash provided by operating activities increased in fiscal 2025 versus fiscal 2024, from $2.27 billion to $2.75 billion, an increase of $481 million.
  - [0001324404-26-000007-live-p0548](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) — Net cash provided by operating activities in 2025 was $2.75 billion, an increase of $481 million compared to $2.27 billion in 2024. The increase in cash flow from operations was due primarily to an increase in gross margin, driven by increased average selling prices and higher sales volume, partially offset by higher natural gas costs. During 2025, net changes in working capital also impacted cash flow from operations by contributing $200 million less toward net cash from operations in 2025 than in 2024. These changes primarily occurred in changes in accounts receivable and inventories.
    - Support: direct; limitation: 
  - [0001324404-26-000007-t0035-r032](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) — Net cash provided by operating activities | 2025-12-31: 2752000000 USD | 2024-12-31: 2271000000 USD
- Finding: Management explained that, in fiscal 2025, the increase in cash flow from operations was due primarily to higher gross margin, driven by increased average selling prices and higher sales volume, partially offset by higher natural gas costs.
  - [0001324404-26-000007-live-p0548](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) — Net cash provided by operating activities in 2025 was $2.75 billion, an increase of $481 million compared to $2.27 billion in 2024. The increase in cash flow from operations was due primarily to an increase in gross margin, driven by increased average selling prices and higher sales volume, partially offset by higher natural gas costs. During 2025, net changes in working capital also impacted cash flow from operations by contributing $200 million less toward net cash from operations in 2025 than in 2024. These changes primarily occurred in changes in accounts receivable and inventories.
    - Support: direct; limitation: 
- Finding: Management also said that, during fiscal 2025, net changes in working capital reduced cash flow from operations by $200 million relative to fiscal 2024, mainly due to changes in accounts receivable and inventories.
  - [0001324404-26-000007-live-p0548](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) — Net cash provided by operating activities in 2025 was $2.75 billion, an increase of $481 million compared to $2.27 billion in 2024. The increase in cash flow from operations was due primarily to an increase in gross margin, driven by increased average selling prices and higher sales volume, partially offset by higher natural gas costs. During 2025, net changes in working capital also impacted cash flow from operations by contributing $200 million less toward net cash from operations in 2025 than in 2024. These changes primarily occurred in changes in accounts receivable and inventories.
    - Support: direct; limitation: 

### Q_OPI_001 — Q_OPI_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0001324404-26-000007-live-p0483](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) | Section: Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Other Segment
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Gross margin in our Other segment increased by $4 million, or 2%, to $205 million in 2025 from $201 million in 2024, and our gross margin percentage was 37.6% in 2025 compared to 40.0% in 2024. The increase in gross margin was due primarily to a 10% increase in average selling prices, which increased gross margin by $44 million. This increase in gross margin was partially offset by a net increase in manufacturing, maintenance and other costs, which decreased gross margin by $22 million, and higher realized natural gas costs, including the impact of realized derivatives, which decreased gross margin by $16 million. Gross margin also includes the impact of a $2 million unrealized net mark-to-market gain on natural gas derivatives in 2024 that did not recur in 2025.
    - Retrieved passage: Gross Margin. Gross margin in our Other segment increased by $4 million, or 2%, to $205 million in 2025 from $201 million in 2024, and our gross margin percentage was 37.6% in 2025 compared to 40.0% in 2024. The increase in gross margin was due primarily to a 10% increase in average selling prices, which increased gross margin by $44 million. This increase in gross margin was partially offset by a net increase in manufacturing, maintenance and other costs, which decreased gross margin by $22 million, and higher realized natural gas costs, including the impact of realized derivatives, which decreased gross margin by $16 million. Gross margin also includes the impact of a $2 million unrealized net mark-to-market gain on natural gas derivatives in 2024 that did not recur in 2025.
  - [0001324404-26-000007-live-p0473](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) | Section: Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → AN Segment
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Gross margin in our AN segment was $79 million in both 2025 and 2024, and our gross margin percentage was 18.8% in 2025 compared to 18.9% in 2024. An 11% increase in average selling prices increased gross margin by $35 million. This increase in gross margin was offset by a 9% decrease in sales volume, which decreased gross margin by $16 million, higher realized natural gas costs, including the impact of realized derivatives, which decreased gross margin by $11 million, a net increase in manufacturing, maintenance and other costs, which decreased gross margin by $7 million, and the impact of a $1 million unrealized net mark-to-market gain on natural gas derivatives in 2024 that did not recur in 2025.
    - Retrieved passage: Gross Margin. Gross margin in our AN segment was $79 million in both 2025 and 2024, and our gross margin percentage was 18.8% in 2025 compared to 18.9% in 2024. An 11% increase in average selling prices increased gross margin by $35 million. This increase in gross margin was offset by a 9% decrease in sales volume, which decreased gross margin by $16 million, higher realized natural gas costs, including the impact of realized derivatives, which decreased gross margin by $11 million, a net increase in manufacturing, maintenance and other costs, which decreased gross margin by $7 million, and the impact of a $1 million unrealized net mark-to-market gain on natural gas derivatives in 2024 that did not recur in 2025.
- R1: **unsupported** — Verified operating_income for 2024-12-31 is missing or ambiguous.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.
- **Unconfirmed (data_unavailable)**: Verified operating_income for 2024-12-31 is missing or ambiguous.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.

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
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0001324404-26-000007-live-p0410](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm) | Section: Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Our total net sales increased $1.15 billion, or 19%, to $7.08 billion in 2025 compared to $5.94 billion in 2024 due primarily to higher average selling prices and, to a lesser extent, higher sales volume.
- R1: **unsupported** — revenue: expected one source row, found 0
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- **Unconfirmed (data_unavailable)**: revenue: expected one source row, found 0
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.

## Execution and limits

- Estimated API cost: USD 0.098200. Model input/output: 33333/8493 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
