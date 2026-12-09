> Offline re-render of saved results; no new model run.

# Financial analysis — PEP

- Filing: [0000077476-26-000007](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm)
- Filing date: 2026-02-03
- Periods: 2024-12-28 (FY 2024, verified) → 2025-12-27 (FY 2025, verified)
- This is a human-review aid. Figures and interpretations require analyst review.

## Financial signals

Signal screening uses Company Facts selected from the same filing and exact period ends, matched to original consolidated iXBRL facts.

NetIncomeLoss represents income attributable to the parent. The cash flow reconciliation may start with consolidated ProfitLoss including noncontrolling interests; the two are presented separately.

- **operating_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.1402987349489407, 'current_margin': 0.12241682193239287, 'margin_change': -0.017881913016547846}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **net_margin_deterioration** — not_triggered
  Calculation details: {'previous_margin': 0.10427417423302197, 'current_margin': 0.08772957146659568, 'margin_change': -0.01654460276642629}
  Screening rule: {'operator': 'lte', 'threshold': -0.02, 'unit': 'margin_change'}
- **revenue_profit_divergence** — triggered
  Calculation details: {'previous_revenue': 91854000000, 'previous_operating_income': 12887000000, 'previous_net_income': 9578000000, 'current_revenue': 93925000000, 'current_operating_income': 11498000000, 'current_net_income': 8240000000}
  Screening rule: {'operator': 'directional', 'description': 'revenue rises and operating income or net income falls'}
  - revenue: 91854000000 USD | 2024-12-28 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-91)
  - revenue: 93925000000 USD | 2025-12-27 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-90)
  - operating_income: 12887000000 USD | 2024-12-28 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-106)
  - operating_income: 11498000000 USD | 2025-12-27 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-105)
  - net_income: 9578000000 USD | 2024-12-28 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-127)
  - net_income: 8240000000 USD | 2025-12-27 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-126)
- **weak_cash_conversion** — unavailable
  Calculation details: {'current_ratio': None}
  Screening rule: {'operator': 'lt', 'threshold': 0.8, 'unit': 'ratio'}
  missing facts
  Missing: ['2025:operating_cash_flow']
- **cash_conversion_deterioration** — unavailable
  Calculation details: {'previous_ratio': None, 'current_ratio': None, 'ratio_change': None}
  Screening rule: {'operator': 'lte', 'threshold': -0.25, 'unit': 'ratio_change'}
  missing facts
  Missing: ['2024:operating_cash_flow', '2025:operating_cash_flow']
- **income_cash_flow_divergence** — unavailable
  Calculation details: {'previous_income': 9578000000, 'current_income': 8240000000, 'previous_cash': None, 'current_cash': None}
  Screening rule: {'operator': 'directional', 'description': 'net income rises and operating cash flow falls'}
  missing facts
  Missing: ['2024:operating_cash_flow', '2025:operating_cash_flow']
- **receivables_outgrow_revenue** — unavailable
  Calculation details: {'balance_growth': None, 'revenue_growth': 0.022546650118666578, 'growth_gap': None}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
  missing facts
  Missing: ['2024:accounts_receivable', '2025:accounts_receivable']
- **inventory_outgrows_revenue** — not_triggered
  Calculation details: {'balance_growth': 0.10158311345646438, 'revenue_growth': 0.022546650118666578, 'growth_gap': 0.0790364633377978}
  Screening rule: {'operator': 'gte', 'threshold': 0.1, 'unit': 'growth_rate_gap'}
- **low_current_ratio** — triggered
  Calculation details: {'current_ratio': 0.8530399218654621}
  Screening rule: {'operator': 'lt', 'threshold': 1.0, 'unit': 'ratio'}
  - current_assets: 27949000000 USD | 2025-12-27 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-325)
  - current_liabilities: 32764000000 USD | 2025-12-27 | [Company Facts](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-347)
- **current_ratio_deterioration** — not_triggered
  Calculation details: {'previous_ratio': 0.8189370877727042, 'current_ratio': 0.8530399218654621, 'ratio_change': 0.03410283409275783}
  Screening rule: {'operator': 'lte', 'threshold': -0.15, 'unit': 'ratio_change'}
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
  Missing: ['2024:operating_cash_flow', '2024:current_long_term_debt', '2025:operating_cash_flow', '2025:current_long_term_debt']

- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2024 | AccountsReceivableNetCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2024 | LongTermDebtCurrent | no_eligible_annual_fact
- **Data diagnostic — data_unavailable**: accounts_receivable | FY 2025 | AccountsReceivableNetCurrent | concept_or_usd_unit_missing
- **Data diagnostic — data_unavailable**: current_long_term_debt | FY 2025 | LongTermDebtCurrent | no_eligible_annual_fact
- **Data diagnostic — concept_mismatch**: operating_cash_flow | 2024-12-28 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: operating_cash_flow | 2024-12-28 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: operating_cash_flow | 2024-12-28 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_mismatch**: operating_cash_flow | 2025-12-27 | Original mapped fact failed statement verification.
- **Data diagnostic — candidate_not_found**: operating_cash_flow | 2025-12-27 | No equal-value candidate passed the target statement, period and unit checks.
- **Data diagnostic — statement_location_mismatch**: operating_cash_flow | 2025-12-27 | Candidate facts require original-statement verification and accounting review.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2024-12-28 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2024-12-28 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2024-12-28 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2024-12-28 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2024-12-28 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: accounts_receivable | 2025-12-27 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — label_aliases_not_configured**: accounts_receivable | 2025-12-27 | No label aliases configured.
- **Data diagnostic — candidate_not_found**: accounts_receivable | 2025-12-27 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.
- **Data diagnostic — concept_not_found**: current_long_term_debt | 2025-12-27 | No eligible fact for the mapped Company Facts concept.
- **Data diagnostic — candidate_not_found**: current_long_term_debt | 2025-12-27 | No verified matching row; aliases or unique statement/context/unit/scale/anchor checks failed.

## Investigation questions

### Q_REV_001 — Q_REV_001

- Execution: completed
- Triggered by: fixed mode
- **Not authorized — candidates for human review:** These excerpts must not be treated as supported findings.
  - [0000077476-26-000007-live-p0294](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm) | Section: Item 7. MD&A → PBNA → IB Franchise
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Net revenue increased 2%, primarily reflecting effective net pricing.
  - [0000077476-26-000007-live-p0301](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm) | Section: Item 7. MD&A → EMEA → LatAm Foods
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Net revenue decreased slightly, primarily reflecting a 5-percentage-point impact of unfavorable foreign exchange translation, partially offset by effective net pricing.
  - [0000077476-26-000007-live-p0297](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm) | Section: Item 7. MD&A → EMEA
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Net revenue increased 8%, primarily reflecting effective net pricing and a 2.5-percentage-point impact of favorable foreign exchange translation, partially offset by an organic volume decline.
  - [0000077476-26-000007-live-p0304](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm) | Section: Item 7. MD&A → EMEA → Asia Pacific Foods
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Net revenue increased 2%, primarily reflecting organic volume growth, partially offset by unfavorable net pricing.
  - [0000077476-26-000007-live-p0288](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm) | Section: Item 7. MD&A → PFNA
    - Rejection: unconfirmed_financial_scope — The source scope could not be confirmed for the investigation target.
    - Unapproved excerpt: Net revenue increased slightly, primarily driven by the favorable impact of acquisitions and effective net pricing, partially offset by a decrease in organic volume.
- Net Revenue: 93925000000 USD | 2025-12-27 | [source](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-90)
- Net Revenue: 91854000000 USD | 2024-12-28 | [source](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-91)
- Net Revenue YoY: 2.254665011866657957192936617 % | ['2024-12-28', '2025-12-27'] | [source](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-91) [source](https://www.sec.gov/Archives/edgar/data/77476/000007747626000007/pep-20251227.htm#f-90)
- R1: **supported** — Verified original financial rows.
- R2: **unsupported** — No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- **Unconfirmed (evidence_insufficient)**: No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.

## Execution and limits

- Estimated API cost: USD 0.006747. Model input/output: 2206/863 tokens; embedding: 60427 tokens. Estimate uses configured standard rates, not billing data.
- Unavailable facts and unsupported question interfaces remain visible as gaps.
- Passage relevance and citation identity do not independently prove semantic support.
- SEC fiscal metadata and filing links are recorded in fiscal-metadata.json.
