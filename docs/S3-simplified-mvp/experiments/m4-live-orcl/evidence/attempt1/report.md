# Financial analysis — ORCL

- Filing: [0001193125-26-277521](https://www.sec.gov/Archives/edgar/data/1341439/000119312526277521/orcl-20260531.htm)
- Filing date: 2026-06-22
- Periods: 2025-05-31 (FY 2025, verified) → 2026-05-31 (FY 2026, verified)
- This is a human-review aid. Figures and interpretations require analyst review.

## Financial signals

Signal screening uses Company Facts selected from the same filing and exact period ends, matched to original consolidated iXBRL facts.

NetIncomeLoss represents income attributable to the parent. The cash flow reconciliation may start with consolidated ProfitLoss including noncontrolling interests; the two are presented separately.

- **operating_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.30798445965957594, 'current_margin': 0.30592217586887777, 'margin_change': -0.0020622837906981717}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **net_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.21678078015296434, 'current_margin': 0.2536781626260077, 'margin_change': 0.03689738247304333}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **revenue_profit_divergence** — not_triggered
  Calculation details: {'previous_revenue': 57399000000, 'previous_operating_income': 17678000000, 'previous_net_income': 12443000000, 'current_revenue': 67357000000, 'current_operating_income': 20606000000, 'current_net_income': 17087000000}
  Screening rule: {'operator': 'directional', 'description': 'revenue rises and operating income or net income falls'}
- **weak_cash_conversion** — not_triggered
  Calculation details: {'current_ratio': 1.8714227190261603}
  Screening rule: {'operator': 'lt', 'threshold': 0.8, 'unit': 'ratio'}
- **cash_conversion_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 1.673310294944949, 'current_ratio': 1.8714227190261603, 'ratio_change': 0.19811242408121132}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'ratio_change'}
- **income_cash_flow_divergence** — not_triggered
  Calculation details: {'previous_income': 12443000000, 'current_income': 17087000000, 'previous_cash': 20821000000, 'current_cash': 31977000000}
  Screening rule: {'operator': 'directional', 'description': 'net income rises and operating cash flow falls'}
- **receivables_outgrow_revenue** — not_triggered
  Calculation details: {'balance_growth': 0.21348445898574434, 'revenue_growth': 0.17348734298506943, 'growth_gap': 0.039997116000674904}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
- **inventory_outgrows_revenue** — unavailable
  Calculation details: {'balance_growth': None, 'revenue_growth': 0.17348734298506943, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2025:inventory', '2026:inventory']
- **low_current_ratio** — not_triggered
  Calculation details: {'current_ratio': 1.1150033521693323}
  Screening rule: {'operator': 'lt', 'threshold': 1.0, 'unit': 'ratio'}
- **current_ratio_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 0.7529638819961401, 'current_ratio': 1.1150033521693323, 'ratio_change': 0.36203947017319227}
  Screening rule: {'operator': 'lte', 'threshold': -0.15, 'unit': 'ratio_change'}
- **low_interest_coverage** — not_triggered
  Calculation details: {'current_ratio': 4.480539247662535}
  Screening rule: {'operator': 'lt', 'threshold': 3.0, 'unit': 'ratio'}
- **interest_coverage_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 4.940749021799888, 'current_ratio': 4.480539247662535, 'relative_change': -0.09314575019026189}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'relative_change'}
- **cash_flow_debt_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'relative_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.2, 'unit': 'relative_change'}
  missing facts
  Missing: ['2025:current_long_term_debt', '2025:noncurrent_long_term_debt', '2026:current_long_term_debt', '2026:noncurrent_long_term_debt']

- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2025 | LongTermDebtCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: noncurrent_long_term_debt | FY 2025 | LongTermDebtNoncurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: inventory | FY 2026 | InventoryNet | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2026 | LongTermDebtCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: noncurrent_long_term_debt | FY 2026 | LongTermDebtNoncurrent | concept_or_usd_unit_missing
- **Data diagnostic — equivalent_concept_substitution**: revenue | 2025-05-31 | Original Concept is not tagged on the statement; a whitelisted synonym with the identical Company Facts value passed original-statement checks.
- **Data diagnostic — equivalent_concept_substitution**: revenue | 2026-05-31 | Original Concept is not tagged on the statement; a whitelisted synonym with the identical Company Facts value passed original-statement checks.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2025-05-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2025-05-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: noncurrent_long_term_debt | 2025-05-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: noncurrent_long_term_debt | 2025-05-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: inventory | 2026-05-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: inventory | 2026-05-31 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: inventory | 2026-05-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2026-05-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2026-05-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: noncurrent_long_term_debt | 2026-05-31 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: noncurrent_long_term_debt | 2026-05-31 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.

## Investigation questions

No investigation questions were selected.

## Execution and limits

- Estimated API cost: USD 0.000000. Model input/output: 0/0 tokens; embedding: 0 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
