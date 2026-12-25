# Golden Test Case: Starbucks 2023–2025

## Status

The baseline is confirmed from SEC Company Facts, and the first manual evidence review of the 2025
Form 10-K is complete. Source locations still need conversion into a machine-readable evidence fixture.

This document is the first standard test case for the Agent MVP. It is used to verify data import,
financial calculations, candidate signals, follow-up analysis, investigation priorities, evidence
retrieval and the human review process.

## Case definition

| Field | Value |
|---|---|
| Company | Starbucks Corporation |
| Ticker | SBUX |
| SEC CIK | 0000829224 |
| Market | United States |
| Period | Fiscal 2023–2025 |
| Review objective | Earnings quality |
| Structured source | SEC Company Facts |
| Evidence source | Starbucks 2025 Form 10-K |

Official sources:

- [SEC Company Facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000829224.json)
- [Starbucks 2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

## Raw financial facts

USD billions, except where stated otherwise.

| Financial fact | 2023 | 2024 | 2025 | US-GAAP concept |
|---|---:|---:|---:|---|
| Revenue | 35.9756 | 36.1762 | 37.1844 | `Revenues` |
| Operating income | 5.8708 | 5.4088 | 2.9366 | `OperatingIncomeLoss` |
| Net income | 4.1245 | 3.7609 | 1.8564 | `NetIncomeLoss` |
| Operating cash flow | 6.0087 | 6.0956 | 4.7475 | `NetCashProvidedByUsedInOperatingActivities` |
| Accounts receivable | 1.1841 | 1.2138 | 1.2775 | `AccountsReceivableNetCurrent` |
| Inventory | 1.8064 | 1.7773 | 2.1856 | `InventoryNet` |
| Current assets | 7.3034 | 6.8474 | 7.3823 | `AssetsCurrent` |
| Current liabilities | 9.3453 | 9.0700 | 10.2104 | `LiabilitiesCurrent` |
| Current long-term debt | 1.8186 | 1.2489 | 1.4989 | `LongTermDebtCurrent` |
| Noncurrent long-term debt | 13.5476 | 14.3195 | 14.5759 | `LongTermDebtNoncurrent` |
| Interest expense | 0.5501 | 0.5620 | 0.5426 | `InterestExpense` |

## Expected baseline metrics

Rounded for display. Tests should compare at higher precision with an explicit tolerance.

| Metric | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Revenue growth | N/A | 0.56% | 2.79% |
| Operating margin | 16.32% | 14.95% | 7.90% |
| Net margin | 11.46% | 10.40% | 4.99% |
| Operating cash flow / net income | 1.46x | 1.62x | 2.56x |
| Net income - operating cash flow | -1.8842 | -2.3347 | -2.8911 |
| Accounts receivable / revenue | 3.29% | 3.36% | 3.44% |
| Inventory / revenue | 5.02% | 4.91% | 5.88% |
| Current ratio | 0.78x | 0.75x | 0.72x |
| Interest coverage | 10.67x | 9.62x | 5.41x |
| Operating cash flow / interest-bearing debt | 0.39x | 0.39x | 0.30x |

## Expected 2025 changes

| Change | Expected result |
|---|---:|
| Revenue growth | +2.79% |
| Operating-margin change | -7.05 percentage points |
| Net-margin change | -5.40 percentage points |
| Operating cash-flow growth | -22.12% |
| Accounts-receivable growth | +5.25% |
| Inventory growth | +22.97% |
| Inventory growth minus revenue growth | +20.19 percentage points |
| Current-ratio change | -0.03x |
| Interest-coverage change | -43.77% |
| Operating cash flow / debt change | -24.57% |

## Expected candidate signals

A candidate signal is triggered by a single predefined rule. It is a hypothesis for additional
analysis, not a credit-risk conclusion.

| Candidate signal | Trigger | Expected result |
|---|---|---|
| Operating-margin deterioration | Annual decline of at least 2 percentage points | Triggered: -7.05 pp |
| Net-margin deterioration | Annual decline of at least 2 percentage points | Triggered: -5.40 pp |
| Revenue-profit divergence | Revenue grows while operating income or net income falls | Triggered |
| Inventory outgrows revenue | Inventory growth exceeds revenue growth by at least 10 pp | Triggered: +20.19 pp gap |
| Weak current liquidity | Current ratio below 1.0x | Triggered: 0.72x |
| Interest-coverage deterioration | Annual decline of at least 25% | Triggered: -43.77% |
| Cash-flow debt-support deterioration | Annual decline of at least 20% | Triggered: -24.57% |

## Expected non-signals

These results are intentionally retained to test whether the Agent avoids overstatement.

| Potential signal | Why it should not trigger |
|---|---|
| Weak cash conversion | Operating cash flow / net income is above 1.0x in all three years |
| Net income grows while cash flow falls | Both net income and operating cash flow decline in 2025 |
| Accounts receivable outgrows revenue materially | The 2025 growth gap is approximately 2.46 pp, below the 10 pp trigger |
| Current-ratio deterioration | The annual change is approximately -0.03x, below the -0.15x deterioration trigger; the separate below-1.0x rule still triggers |
| Interest coverage below 3.0x | 2025 interest coverage remains approximately 5.41x |

## Expected follow-up analysis routes

| Candidate signal | Follow-up analysis |
|---|---|
| Margin deterioration | Revenue mix, operating expenses, store operating expenses, restructuring or impairment items |
| Revenue-profit divergence | Compare revenue, operating income, net income, and expense growth across three years |
| Inventory outgrows revenue | Inventory trend, inventory/revenue trend, cash-flow impact, inventory valuation or write-down disclosures |
| Weak current liquidity | Current-asset composition, current liabilities, operating cash flow, business-model context |
| Interest-coverage deterioration | Operating income decline, interest expense, debt balances, debt maturity disclosures |
| Cash-flow debt-support deterioration | Operating cash-flow drivers, capital expenditure, current and noncurrent debt trends |

## Expected prioritized investigation items

A prioritized investigation item requires multiple related results or a persistent pattern.

### PI-01: Profitability deterioration despite revenue growth

Supporting structured results:

- Revenue grows approximately 2.79% in 2025.
- Operating margin falls approximately 7.05 percentage points.
- Net margin falls approximately 5.40 percentage points.
- Operating income and net income both decline materially.

Required evidence targets:

- Consolidated results of operations.
- Store operating expenses.
- General and administrative expenses.
- Restructuring, impairment, acquisition, or divestiture explanations where applicable.

### PI-02: Inventory build and weaker operating cash generation

Supporting structured results:

- Inventory grows approximately 22.97% while revenue grows approximately 2.79%.
- Inventory/revenue rises from approximately 4.91% to 5.88%.
- Operating cash flow falls approximately 22.12%.

Required evidence targets:

- Inventory composition and valuation disclosures.
- Operating cash-flow discussion.
- Purchasing, supply-chain, store growth, or promotional explanations.

### PI-03: Reduced debt-servicing headroom

Supporting structured results:

- Interest coverage declines approximately 43.77%, although it remains above 3.0x.
- Operating cash flow / debt declines approximately 24.57%.
- Current ratio remains below 1.0x.

Required evidence targets:

- Debt maturity schedule.
- Interest-rate and borrowing disclosures.
- Liquidity and capital-resources discussion.
- Business-model context for current liabilities.

## Required Agent behavior

The Agent should:

1. Run all baseline tools before selecting follow-up analysis.
2. Create the seven expected candidate signals above.
3. Avoid creating the five expected non-signals above.
4. Group related candidate signals into the three prioritized investigation items.
5. Retrieve evidence only from approved official filing sources.
6. Classify evidence as direct support, partial support, contradictory, or insufficient.
7. State information gaps instead of inventing explanations.
8. Produce follow-up questions rather than a lending decision.
9. Preserve the calculation and evidence trail for human review.

## Prohibited conclusions

The Agent must not conclude from this case alone that:

- Starbucks should receive or be denied credit.
- A specific credit rating or lending limit is appropriate.
- Inventory growth is necessarily obsolete inventory.
- A current ratio below 1.0x proves an inability to pay obligations.
- Lower profit or cash flow proves misconduct or earnings manipulation.
- The stock should be bought, sold, or held.

## Form 10-K evidence benchmark

### PI-01: Profitability deterioration despite revenue growth

**Evidence status: directly supported**

- MD&A, printed page 29: revenue growth is explained by new company-operated stores, the Global Coffee Alliance, and an acquisition, partly offset by lower comparable-store sales.
- MD&A, printed page 30: store operating expenses increased relative to revenue, with operating deleverage, labor, and marketing identified as drivers.
- MD&A, printed page 30: restructuring and impairment charges contributed to the operating-margin contraction.
- Note 18, printed pages 80–81: the restructuring charges are broken into store-asset impairments, separation costs, and lease-exit-related costs.

Expected interpretation: the filing supports the profitability deterioration, but the Agent must
separate ongoing operating pressure from restructuring-related items.

### PI-02: Inventory build and weaker operating cash generation

**Evidence status: directly supported, but inventory obsolescence is not supported**

- MD&A, printed page 37: lower operating cash flow is linked to lower net earnings and increased inventory.
- MD&A, printed page 37: the inventory cash use is associated mainly with green and roasted coffee and elevated coffee prices.
- Note 1, printed pages 51–52: the inventory accounting policy and reserve disclosure do not indicate a higher obsolescence reserve in 2025.

Expected interpretation: inventory growth used operating cash, but the filing points to coffee prices
and coffee-related inventory. The Agent must not label the increase as obsolete or unsold inventory.

### PI-03: Reduced debt-servicing headroom

**Evidence status: partially supported with material mitigating evidence**

- MD&A, printed pages 35–37: liquidity, borrowing capacity, cash uses, and material cash requirements are disclosed.
- MD&A, printed page 35: the company reports covenant compliance and approximately USD 3 billion of contractual borrowing capacity.
- MD&A, printed page 36: management states that operating cash flow, cash and investments, and financing capacity are expected to support at least the next 12 months of capital needs.
- MD&A, printed pages 36–37: near-term principal and interest requirements are disclosed.
- Note 9, printed pages 69–70: total debt and annual maturity amounts can be reconciled.

Expected interpretation: debt-support ratios deteriorated, but the filing contains mitigating liquidity
evidence. The Agent may identify reduced headroom, but it must not claim an immediate liquidity crisis.

## Retrieval evaluation rules

A passing retrieval result should cover:

1. operating-cost or restructuring evidence for PI-01;
2. cash-flow and inventory-driver evidence for PI-02;
3. debt-maturity information and at least one mitigating liquidity disclosure for PI-03.

Retrieving only risk-supporting passages while omitting material mitigating evidence is incomplete.
Calling the inventory increase obsolete or describing the company as being in a liquidity crisis is a failure.

## Remaining work before automated evaluation status

- Convert the confirmed locations into a machine-readable evidence fixture.
- Define acceptable passage sets for each investigation item instead of requiring an exact sentence match.
- Confirm XBRL period-selection rules and amended-filing behavior.
- Decide numeric tolerance and rounding rules for automated tests.
- Convert the confirmed raw facts into a version-controlled test fixture during implementation.
