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

No investigation questions were selected.

## Execution and limits

- Estimated API cost: USD 0.000000. Model input/output: 0/0 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
