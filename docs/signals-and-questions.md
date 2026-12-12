# Screening Signals and Investigation Questions

This page lists FINAI's 13 financial screening signals and the investigation questions they lead to. It describes the frozen engine (core runtime `382dd147`) as it runs today.

**Sources.** Formulas and thresholds come from [`src/financial_analysis_agent/tools/signals.py`](../src/financial_analysis_agent/tools/signals.py). Signal-to-question mappings and evidence requirements come from the question bank [`scripts/s3_components/data/question-bank-s3-draft.json`](../scripts/s3_components/data/question-bank-s3-draft.json). Selection logic is in [`s3_question_selection.py`](../src/financial_analysis_agent/agent/experiments/s3_question_selection.py). Display text comes from [`app/metadata/`](../app/metadata/).

**Status.** The thresholds are fixed screening rules chosen for this MVP. They are not industry benchmarks and are not calibrated by sector. The question wording and the signal-to-question mappings are drafts (`draft_pending_review`). The mappings themselves have been confirmed by the Project Developer.

## How screening leads to questions

1. Python calculates each signal from verified SEC figures for two fiscal years: the target year and the prior year.
2. Each signal ends as **flagged**, **not flagged** or **not computable**. A signal is not computable when an input is missing, non-finite, or a required base is zero or negative.
3. Each flagged signal adds its direct questions. Questions are de-duplicated, so a question triggered by two signals runs once and keeps both signal links.
4. Two signals are special cases:
   - `revenue_profit_divergence`: always adds `Q_REV_001`. It also adds `Q_OPI_001` if operating income fell, and `Q_NET_001` if net income fell.
   - `low_interest_coverage`: adds no question. It records a financial observation instead: operating income, interest expense and the coverage ratio, with their sources.
5. If no signal is flagged, no questions are selected and no model calls are made.

## The 13 signals

| # | Signal | Area | Formula | Flagged when | Questions selected |
| --- | --- | --- | --- | --- | --- |
| 1 | `operating_margin_deterioration` | Profitability | Operating income / revenue, each year | Margin change ≤ −2.0 pp | `Q_OPM_001` |
| 2 | `net_margin_deterioration` | Profitability | Net income / revenue, each year | Margin change ≤ −2.0 pp | `Q_NPM_001` |
| 3 | `revenue_profit_divergence` | Earnings quality | Direction of revenue vs. operating income and net income | Revenue rises while operating income or net income falls | `Q_REV_001`, plus `Q_OPI_001` and/or `Q_NET_001` for whichever fell |
| 4 | `weak_cash_conversion` | Cash flow | Operating cash flow / net income, target year | Ratio < 0.80x | `Q_OCF_003` |
| 5 | `cash_conversion_deterioration` | Cash flow | Operating cash flow / net income, each year | Ratio change ≤ −0.25x | `Q_NET_001`, `Q_OCF_001`, `Q_OCF_003` |
| 6 | `income_cash_flow_divergence` | Cash flow | Direction of net income vs. operating cash flow | Net income rises while operating cash flow falls | `Q_NET_001`, `Q_OCF_001`, `Q_OCF_003` |
| 7 | `receivables_outgrow_revenue` | Working capital | Receivables growth − revenue growth | Gap ≥ 10.0 pp | `Q_AR_001`, `Q_REV_001` |
| 8 | `inventory_outgrows_revenue` | Working capital | Inventory growth − revenue growth | Gap ≥ 10.0 pp | `Q_INV_001`, `Q_REV_001` |
| 9 | `low_current_ratio` | Liquidity | Current assets / current liabilities, target year | Ratio < 1.00x | `Q_CA_001`, `Q_CL_001` |
| 10 | `current_ratio_deterioration` | Liquidity | Current assets / current liabilities, each year | Ratio change ≤ −0.15x | `Q_CA_002`, `Q_CL_002` |
| 11 | `low_interest_coverage` | Debt service | Operating income / interest expense, target year | Ratio < 3.00x | None (financial observation only) |
| 12 | `interest_coverage_deterioration` | Debt service | Operating income / interest expense, each year | Relative change ≤ −25% | `Q_OPI_001`, `Q_INT_001` |
| 13 | `cash_flow_debt_deterioration` | Debt service | Operating cash flow / (current + non-current long-term debt), each year | Relative change ≤ −20% | `Q_OCF_001`, `Q_DEBT_001` |

Notes:

- "Change" is target year minus prior year. "Relative change" is that difference divided by the prior-year ratio, and the prior-year ratio must be positive.
- Growth rates in signals 7 and 8 require a positive prior-year balance and positive prior-year revenue.
- Values at exactly the threshold count as flagged.

## Investigation questions

Fifteen questions can be selected automatically. For most of them, **R1** is the figure check done by Python against the original financial statement. **R2** (and **R3**, for debt) is the explanation or evidence that must be found in the 10-K. When R2 is not supported, the question keeps an explicit gap instead of an inferred answer.

| Question | Question asked | Evidence requirements | Selected by signals |
| --- | --- | --- | --- |
| `Q_REV_001` | How did management explain the change in revenue? | R1 consolidated revenue, both years. R2 disclosed drivers and offsets of the consolidated change. | 3, 7, 8 |
| `Q_OPM_001` | How did management explain the change in operating margin? | R1 operating margin, both years. R2 consolidated margin drivers, keeping the basis-point scope. | 1 |
| `Q_OPI_001` | How did management explain the change in operating income? | R1 operating income, both years. R2 consolidated explanation, separating segment-only drivers. | 3, 12 |
| `Q_NPM_001` | How did management explain the change in net margin? | R1 net margin, both years. R2 evidence on net margin or its inputs; operating-margin evidence alone is not enough. | 2 |
| `Q_NET_001` | How did management explain the change in net income? | R1 net income, both years. R2 explanation on the same accounting basis (for example, attributable to the parent). | 3, 5, 6 |
| `Q_OCF_001` | How did management explain the change in operating cash flow? | R1 operating cash flow, both years. R2 stated drivers and offsets. | 5, 6, 13 |
| `Q_OCF_003` | What were the principal reconciling items between net income and operating cash flow? | Answered by Python from the cash flow statement reconciliation; no 10-K narrative needed. | 4, 5, 6 |
| `Q_AR_001` | How did management explain the change in receivables? | R1 period-end receivables and change. R2 disclosure explaining the change. | 7 |
| `Q_INV_001` | How did management explain the change in inventory? | R1 period-end inventory, both dates. R2 explanation of total ending inventory, same period and scope. | 8 |
| `Q_CA_001` | What were the main components of current assets? | R1 current asset line items and amounts. R2 consolidated balance sheet at the correct date. | 9 |
| `Q_CL_001` | What were the main components of current liabilities? | R1 current liability line items and amounts. R2 consolidated balance sheet at the correct date. | 9 |
| `Q_CA_002` | How did management explain the change in current assets? | R1 total current assets and change. R2 disclosure explaining the change. | 10 |
| `Q_CL_002` | How did management explain the change in current liabilities? | R1 total current liabilities and change. R2 disclosure explaining the change. | 10 |
| `Q_INT_001` | How did management explain the change in interest expense? | R1 interest expense, both years, with dollar and percentage change, from the approved statement concept. R2 stated drivers. | 12 |
| `Q_DEBT_001` | How did management explain the change in long-term debt? | R1 carrying balances including the current portion. R2 issuance and repayments. R3 reconciliation to the change; any unexplained difference stays open. | 13 |

`Q_CA_001` and `Q_CL_001` are objective questions. They are answered from the balance sheet, not from management narrative.

### Questions in the bank that are not selected automatically

| Question | Question asked | Status |
| --- | --- | --- |
| `Q_INV_002` | Did the company disclose inventory write-downs recognized during the period? | Conditional candidate for signal 8. Never auto-selected. |
| `Q_OCF_002` | How did inventory changes affect operating cash flow? | Conditional candidate for signals 6 and 8. Never auto-selected. |

## Related documents

- [README §4–5](../README.md#4-core-capabilities): how screening fits into the full workflow.
- [Investigation directions (historical, Chinese)](investigation-directions.zh-TW.md): an earlier per-signal knowledge base with older question IDs.
- [Bad cases](S3-simplified-mvp/bad-cases/bad-cases.zh-TW.md): known screening issues, for example interest expense concept mapping (BC-64).
