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

No investigation questions were selected.

## Execution and limits

- Estimated API cost: USD 0.000000. Model input/output: 0/0 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
