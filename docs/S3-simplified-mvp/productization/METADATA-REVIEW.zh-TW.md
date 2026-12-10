# S3 Workbench｜UI Metadata 完整對照表（待專案開發者確認）

2026-12-10，Claude 由 `app/metadata/` 兩份草稿產生（`question-rationale.draft.json`、`signal-display.draft.json`，版本 `question-rationale-draft-1`、`signal-display-draft-1`）。內容與 M1 草稿相同，本次未修改文字。

- 這些 metadata 只用於 UI 顯示：不送進模型，不改題庫、Prompt、檢索、證據授權或 runtime 指紋。
- 訊號與題目的對應、數值、門檻與觸發狀態一律在顯示時讀取 `screening.json`／`selection.json`，不寫在 metadata。
- 理由文字只寫一般財務分析意義，不含公司名稱、數字或預告答案（自動測試檢查）。
- 確認後把兩份檔案的 `status` 改為已核准；畫面上的 Draft 標示會自動移除。

## 1. 15 題 Investigation Rationale 與 Objective

「Cached Demo 中出現」欄列出實際選到該題的保存結果，沒有選到的題目在 V1 Demo 中看不到畫面。

| # | 題目 ID | 題目名稱（title） | 分析角度（lens） | Why are we asking this? | Investigation objective | Cached Demo 中出現 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `Q_REV_001` | Revenue change | Growth and earnings quality | Revenue is the base for margin, working-capital and cash-flow analysis. When revenue moves differently from profit, receivables or inventory, knowing what drove it (volume, price, mix, currency, acquisitions or divestitures) shows whether the reported level reflects the ongoing business. | Identify the drivers and offsets management discloses for the change in consolidated revenue between the two fiscal years. | MDLZ-da2f8ed9, VZ-bb9bd377, VZ-1c7a5f6b |
| 2 | `Q_INV_001` | Inventory balance change | Working capital | Inventory growing faster than sales ties up cash and can reflect a planned build, slower demand or exposure to obsolescence. The reason determines whether the build matters for liquidity, valuation or neither. | Find management's stated reasons for the change in total period-end inventory, for the same period and consolidated scope. | — |
| 3 | `Q_AR_001` | Receivables change | Working capital and revenue quality | Receivables rising faster than revenue can come from changes in credit terms, customer mix, timing of sales or slower collection. Each affects cash conversion and how much of reported revenue has turned into cash. | Identify management's explanation of the change in period-end accounts receivable. | — |
| 4 | `Q_OCF_001` | Operating cash flow change | Cash generation and debt service | Operating cash flow shows whether earnings turn into cash and what is available to service debt. Before relying on reported profit, the drivers of a change in operating cash flow (working capital, timing items or one-off payments) need to be understood. | Identify management's stated drivers and offsets for the change in operating cash flow. | UNP-1c7a5f6b |
| 5 | `Q_OCF_003` | Net income to operating cash flow | Earnings quality | The reconciliation from net income to operating cash flow shows which non-cash charges and working-capital movements separate accounting profit from cash generation. It is a core check on the quality of earnings. | Identify the principal reconciling items between net income and operating cash flow in the target year's cash flow statement. | UNP-1c7a5f6b |
| 6 | `Q_OPM_001` | Operating margin change | Profitability | Operating margin measures how much of each revenue dollar remains after operating costs. A change can come from costs, pricing, mix, one-off charges or other operating factors; separating recurring from non-recurring drivers helps judge the profitability trend. | Identify management-disclosed factors explaining the change in consolidated operating margin. | MDLZ-da2f8ed9 |
| 7 | `Q_OPI_001` | Operating income change | Profitability | Operating income is core business profit before financing and tax, and it is the numerator of interest coverage. When it moves against revenue or against the interest burden, the drivers, and whether they apply to the whole company or only to segments, show what changed in the core business. | Identify management's explanation of the consolidated operating income change, distinguishing segment-only drivers. | MDLZ-da2f8ed9 |
| 8 | `Q_NPM_001` | Net margin change | Profitability | Net margin reflects profitability after all costs, including financing, tax and non-operating items. A change that operating margin does not explain may come from items below operating income. | Find evidence that addresses net margin or its inputs (net income and revenue); evidence about operating margin alone is not enough. | MDLZ-da2f8ed9 |
| 9 | `Q_NET_001` | Net income change | Profitability and earnings quality | Net income underlies many credit and valuation measures. Changes can stem from operating performance, financing costs, tax or non-recurring items, and the accounting basis (for example, attributable to the parent) must match before net income is used further. | Identify management's explanation of the net income change on a consistent accounting basis. | MDLZ-da2f8ed9, UNP-1c7a5f6b, VZ-bb9bd377, VZ-1c7a5f6b |
| 10 | `Q_CA_001` | Current assets components | Liquidity | A low current ratio means short-term obligations are large relative to current assets. The composition of current assets (cash, receivables, inventory and others) shows how readily they can meet obligations due within a year. | List the current asset line items and amounts on the consolidated balance sheet at the reporting date. | MDLZ-da2f8ed9, UNP-1c7a5f6b, ORCL-1c7a5f6b, SHW-bb9bd377, SHW-1c7a5f6b, VZ-bb9bd377, VZ-1c7a5f6b |
| 11 | `Q_CA_002` | Current assets change | Liquidity | A falling current ratio can come from lower current assets. Knowing which components declined, and why, distinguishes weaker liquidity from cash deliberately used elsewhere. | Identify management's explanation of the change in total current assets. | — |
| 12 | `Q_CL_001` | Current liabilities components | Liquidity | The counterpart of current assets: the composition of current liabilities (payables, short-term borrowings, current maturities of debt) shows what falls due within a year and how it is funded. | List the current liability line items and amounts on the consolidated balance sheet at the reporting date. | MDLZ-da2f8ed9, UNP-1c7a5f6b, ORCL-1c7a5f6b, SHW-bb9bd377, SHW-1c7a5f6b, VZ-bb9bd377, VZ-1c7a5f6b |
| 13 | `Q_CL_002` | Current liabilities change | Liquidity | Higher current liabilities, for example debt moving into current maturities or higher payables, can lower the current ratio. The reason matters for refinancing needs and liquidity assessment. | Identify management's explanation of the change in total current liabilities. | — |
| 14 | `Q_INT_001` | Interest expense change | Leverage and debt service | Interest expense links borrowing levels and rates to profitability. Weaker interest coverage can come from more debt, higher rates or lower operating income; explaining interest expense isolates the financing side. | Verify interest expense for both years and identify management's stated drivers of the change. | — |
| 15 | `Q_DEBT_001` | Long-term debt change | Leverage and debt service | Changes in long-term debt affect leverage, refinancing needs and the capacity of operating cash flow to service debt. Reconciling issuance and repayments with the change in carrying amount shows whether financing cash flows explain the movement. | Verify long-term debt balances including the current portion, identify the year's issuance and repayments, and reconcile them to the change; leave any unexplained difference open. | — |

## 2. 13 個財務訊號的顯示對照

「篩選規則（畫面文字）」由 UI 依引擎的 `rule` 產生，門檻來自 `screening.json`，附上引擎原始 `rule` 供核對。單位代號：`fraction_pct` = value x 100, shown as %；`pp` = value x 100, shown as percentage points；`ratio_x` = shown as x (times)；`rel_pct` = value x 100, shown as % change；`usd` = value / 1,000,000, shown as USD million。

| # | 訊號 ID | 顯示名稱 | 公式說明 | 圖表類型 | 顯示欄位（`values` 欄位 → 單位） | 指標名稱 | 篩選規則（畫面文字） | 引擎 `rule` | Cached Demo 中觸發 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `operating_margin_deterioration` | Operating margin deterioration | Operating income / revenue, each year; change = current - prior | `two_period` | previous: `previous_margin` → fraction_pct; current: `current_margin` → fraction_pct; change: `margin_change` → pp | Operating margin | Change in operating margin at or below −2.0 pp | `{"operator": "lte", "threshold": -0.02, "unit": "margin_change"}` | MDLZ-da2f8ed9 |
| 2 | `net_margin_deterioration` | Net margin deterioration | Net income / revenue, each year; change = current - prior | `two_period` | previous: `previous_margin` → fraction_pct; current: `current_margin` → fraction_pct; change: `margin_change` → pp | Net margin | Change in net margin at or below −2.0 pp | `{"operator": "lte", "threshold": -0.02, "unit": "margin_change"}` | MDLZ-da2f8ed9 |
| 3 | `revenue_profit_divergence` | Revenue-profit divergence | Revenue rises while operating income or net income falls | `directional_pairs` | Revenue: `previous_revenue`→`current_revenue` → usd; Operating income: `previous_operating_income`→`current_operating_income` → usd; Net income: `previous_net_income`→`current_net_income` → usd | — | Revenue rises and operating income or net income falls | `{"operator": "directional", "description": "revenue rises and operating income or net income falls"}` | MDLZ-da2f8ed9, VZ-bb9bd377, VZ-1c7a5f6b |
| 4 | `weak_cash_conversion` | Weak cash conversion | Operating cash flow / net income, target year | `current_vs_threshold` | current: `current_ratio` → ratio_x | Cash conversion (OCF / NI) | Cash conversion (OCF / NI) below 0.80x | `{"operator": "lt", "threshold": 0.8, "unit": "ratio"}` | — |
| 5 | `cash_conversion_deterioration` | Cash conversion deterioration | Operating cash flow / net income, each year; change = current - prior | `two_period` | previous: `previous_ratio` → ratio_x; current: `current_ratio` → ratio_x; change: `ratio_change` → ratio_x | Cash conversion (OCF / NI) | Change in cash conversion (OCF / NI) at or below −0.25x | `{"operator": "lte", "threshold": -0.25, "unit": "ratio_change"}` | — |
| 6 | `income_cash_flow_divergence` | Income-cash flow divergence | Net income rises while operating cash flow falls | `directional_pairs` | Net income: `previous_income`→`current_income` → usd; Operating cash flow: `previous_cash`→`current_cash` → usd | — | Net income rises and operating cash flow falls | `{"operator": "directional", "description": "net income rises and operating cash flow falls"}` | UNP-1c7a5f6b |
| 7 | `receivables_outgrow_revenue` | Receivables outgrow revenue | Receivables growth - revenue growth | `growth_comparison` | a: `balance_growth` → rel_pct (Receivables growth); b: `revenue_growth` → rel_pct (Revenue growth); change: `growth_gap` → pp | Growth gap | Growth gap at or above 10.0 pp | `{"operator": "gte", "threshold": 0.1, "unit": "growth_rate_gap"}` | — |
| 8 | `inventory_outgrows_revenue` | Inventory outgrows revenue | Inventory growth - revenue growth | `growth_comparison` | a: `balance_growth` → rel_pct (Inventory growth); b: `revenue_growth` → rel_pct (Revenue growth); change: `growth_gap` → pp | Growth gap | Growth gap at or above 10.0 pp | `{"operator": "gte", "threshold": 0.1, "unit": "growth_rate_gap"}` | — |
| 9 | `low_current_ratio` | Low current ratio | Current assets / current liabilities, target year | `current_vs_threshold` | current: `current_ratio` → ratio_x | Current ratio | Current ratio below 1.00x | `{"operator": "lt", "threshold": 1.0, "unit": "ratio"}` | MDLZ-da2f8ed9, UNP-1c7a5f6b, ORCL-1c7a5f6b, SHW-bb9bd377, SHW-1c7a5f6b, VZ-bb9bd377, VZ-1c7a5f6b |
| 10 | `current_ratio_deterioration` | Current ratio deterioration | Current assets / current liabilities, each year; change = current - prior | `two_period` | previous: `previous_ratio` → ratio_x; current: `current_ratio` → ratio_x; change: `ratio_change` → ratio_x | Current ratio | Change in current ratio at or below −0.15x | `{"operator": "lte", "threshold": -0.15, "unit": "ratio_change"}` | — |
| 11 | `low_interest_coverage` | Low interest coverage | Operating income / interest expense, target year | `current_vs_threshold` | current: `current_ratio` → ratio_x | Interest coverage | Interest coverage below 3.00x | `{"operator": "lt", "threshold": 3.0, "unit": "ratio"}` | — |
| 12 | `interest_coverage_deterioration` | Interest coverage deterioration | Operating income / interest expense, each year; relative change = (current - prior) / prior | `two_period` | previous: `previous_ratio` → ratio_x; current: `current_ratio` → ratio_x; change: `relative_change` → rel_pct | Interest coverage | Relative change in interest coverage at or below −25.0% | `{"operator": "lte", "threshold": -0.25, "unit": "relative_change"}` | — |
| 13 | `cash_flow_debt_deterioration` | Cash flow to debt deterioration | Operating cash flow / (current + noncurrent long-term debt), each year; relative change = (current - prior) / prior | `two_period` | previous: `previous_ratio` → ratio_x; current: `current_ratio` → ratio_x; change: `relative_change` → rel_pct | Cash flow to debt | Relative change in cash flow to debt at or below −20.0% | `{"operator": "lte", "threshold": -0.2, "unit": "relative_change"}` | — |

## 3. 運算子與圖表類型的文字

| 引擎 operator | 畫面文字 |
| --- | --- |
| `lt` | below |
| `lte` | at or below |
| `gte` | at or above |
| `directional` | direction test |

| 圖表類型 | 呈現 |
| --- | --- |
| `two_period` | 前期與本期兩條長條；規則看的是變動，門檻寫在規則列 |
| `current_vs_threshold` | 本期一條長條，加琥珀色門檻虛線 |
| `growth_comparison` | 兩個成長率，以 0 為中線，可呈現負成長 |
| `directional_pairs` | 每個項目兩期長條；觀察結果只以 ▲▼ 表示方向，不計算差額（2026-12-10 已確認） |

## 4. 需要確認

1. 15 題的 title、lens、Why、Objective 文字是否可用，或需要改寫哪幾題。
2. 13 個訊號的顯示名稱、公式說明、圖表類型與單位對照。
3. 訊號結果固定寫「Rule met — flagged for review (not a confirmed financial risk)」，未觸發為「Rule not met — not flagged」，無法計算為「Not computable — missing: …」。
