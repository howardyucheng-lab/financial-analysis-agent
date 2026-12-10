# Human review status

- Run: `live-SBUX-20261210T082824Z-ccec46` (SBUX, Starbucks Corporation)
- Report decision: **Approved**
- Decided by M4 Reviewer (self-entered, not verified) at 2026-12-10T08:29:41.643535+00:00
- Reviewer name is self-entered and not verified in V1. Each name has its own review workspace.
- Review aid only. Figures and interpretations require analyst review. Screening signals are not confirmed financial risks. This tool does not make credit decisions.

| Question | AI status | Human decision | Reviewer | Notes |
| --- | --- | --- | --- | --- |
| Q_NET_001 | Evidence insufficient | Approve | M4 Reviewer |  |
| Q_OCF_001 | Scope pending | Approve | M4 Reviewer |  |
| Q_OCF_003 | Answered | Approve | M4 Reviewer |  |
| Q_CA_001 | Answered | Approve | M4 Reviewer |  |
| Q_CL_001 | Answered | Approve | M4 Reviewer |  |

The AI analysis below is reproduced unchanged from the saved engine output (composer/investigation-report.md).

---
# S3 查核報告 · SBUX

- 申報 0000829224-26-000162 · [原始申報](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm)
- 比較期 FY2025 (2025-09-28) → FY2026 (2026-09-27)

## Q_NET_001 · How did management explain the change in net income during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net income attributable to parent | FY2025（2025-09-28） | 1,856.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-113) |
| Net income attributable to parent | FY2026（2026-09-27） | 2,526.70 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-112) |
| Net income attributable to parent change | FY2025（2025-09-28） → FY2026（2026-09-27） | 670.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-113) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-112) |
| Net income attributable to parent change rate | FY2025（2025-09-28） → FY2026（2026-09-27） | 36.11 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-113) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-112) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 背景線索 · [0000829224-26-000162-live-p0300](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2026 COMPARED TO FISCAL 2025

**摘錄 1**

> The combination of these changes resulted in an overall increase in operating margin of 180 basis points in fiscal 2026 when compared to fiscal 2025.

- 判定 · MINI：背景（摘錄 1）
- 此摘錄可供定位相關章節，本次保存結果未認定它能解釋所問變動。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../Q_NET_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認淨利變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.
- MINI R2 · unsupported · No passage directly explains the change in net income for the period.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | context | context | Mentions an operating margin increase, not net income.；Explains operating margin, not net income.；Does not address net income change. |
| 候選 2 | MINI | highly_relevant | partial | Explains operating cash flow change, but not net income change.；Addresses cash flow change and references higher net earnings, but not a direct explanation of net income change.；Relevant to cash flow only, not net income. |
| 候選 3 | MINI | context | context | States total net revenues increased, which can be part of MD&A context but does not explain net income change.；Revenue change only; no net income explanation.；No direct net income explanation. |

## Q_OCF_001 · How did management explain the change in operating cash flow during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net cash provided by/(used in) operating activities | FY2026（2026-09-27） | 4,988.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-301) |
| Net cash provided by/(used in) operating activities | FY2025（2025-09-28） | 4,747.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-302) |
| Net cash provided by/(used in) operating activities YoY | FY2025（2025-09-28） → FY2026（2026-09-27） | 5.07 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-302) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-301) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-26-000162-live-p0346](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm)

Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY, AND CAPITAL RESOURCES → Cash Flows

**摘錄 1**

> Cash provided by operating activities was $5.0 billion for fiscal 2026, compared to $4.7 billion for fiscal 2025. The change was primarily driven by higher net earnings and favorable changes in working capital, primarily related to income taxes payable and inventories, partially offset by the impact of non-cash adjustments to net earnings, primarily driven by the gain associated with the divestiture of our China retail operations, lower non-cash lease costs and lower disposal and impairment losses.

- 判定 · MINI：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營業現金流變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2026 相對 FY2025 的營業現金流變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../Q_OCF_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.
- MINI R2 · supported · Management directly explains the change in operating cash flow and includes stated drivers and offsets.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly explains the change in cash provided by operating activities and states drivers and offsets.；Explains operating cash flow for fiscal 2026 versus fiscal 2025 only.；Covers fiscal 2026 versus fiscal 2025 only. |

## Q_OCF_003 · What were the principal reconciliation items between net income and operating cash flow during the period?

### 查核摘要 · Investigation Summary

**查核狀態：已回答（Answered）**

本題的保存查核需求均已獲支持。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net earnings including noncontrolling interests | FY2026（2026-09-27） | 2,526.10 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-250) |
| Depreciation and amortization | FY2026（2026-09-27） | 1,595.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-253) |
| Deferred income taxes, net | FY2026（2026-09-27） | 144.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-256) |
| Income earned from equity method investees, net | FY2026（2026-09-27） | -297.70 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-259) |
| Distributions received from equity method investees | FY2026（2026-09-27） | 187.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-262) |
| Net gain resulting from divestiture of certain operations | FY2026（2026-09-27） | -536.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-265) |
| Stock-based compensation | FY2026（2026-09-27） | 368.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-268) |
| Non-cash lease costs | FY2026（2026-09-27） | 1,303.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-271) |
| Loss on disposal, impairment, and accelerated amortization of assets | FY2026（2026-09-27） | 685.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-274) |
| Other | FY2026（2026-09-27） | 4.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-277) |
| Accounts receivable | FY2026（2026-09-27） | -2.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-280) |
| Inventories | FY2026（2026-09-27） | -176.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-283) |
| Income taxes payable | FY2026（2026-09-27） | 427.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-286) |
| Accounts payable | FY2026（2026-09-27） | 224.10 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-289) |
| Deferred revenue | FY2026（2026-09-27） | -62.70 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-292) |
| Operating lease liability | FY2026（2026-09-27） | -1,630.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-295) |
| Other operating assets and liabilities | FY2026（2026-09-27） | 227.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-298) |
| Net cash provided by/(used in) operating activities | FY2026（2026-09-27） | 4,988.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-301) |

### 結構化勾稽 · Structured Reconciliation

- 核對合計 · USD million 4,988.40
- Net earnings including noncontrolling interests · 2,526.10 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-250)
- Depreciation and amortization · 1,595.00 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-253)
- Deferred income taxes, net · 144.40 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-256)
- Income earned from equity method investees, net · -297.70 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-259)
- Distributions received from equity method investees · 187.90 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-262)
- Net gain resulting from divestiture of certain operations · -536.30 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-265)
- Stock-based compensation · 368.60 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-268)
- Non-cash lease costs · 1,303.00 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-271)
- Loss on disposal, impairment, and accelerated amortization of assets · 685.50 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-274)
- Other · 4.80 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-277)
- Accounts receivable · -2.60 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-280)
- Inventories · -176.40 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-283)
- Income taxes payable · 427.30 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-286)
- Accounts payable · 224.10 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-289)
- Deferred revenue · -62.70 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-292)
- Operating lease liability · -1,630.50 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-295)
- Other operating assets and liabilities · 227.90 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-298)
- Net cash provided by/(used in) operating activities · 4,988.40 USD million · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-301)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Original consolidated statement rows, presentation signs, USD, annual context and sum verified.
- R2 · supported · Original consolidated statement rows, presentation signs, USD, annual context and sum verified.

## Q_CA_001 · What were the main components of current assets at the reporting date?

### 查核摘要 · Investigation Summary

**查核狀態：已回答（Answered）**

本題的保存查核需求均已獲支持。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Cash and cash equivalents | FY2026（2026-09-27） | 3,679.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-172) |
| Short-term investments | FY2026（2026-09-27） | 184.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-174) |
| Accounts receivable, net | FY2026（2026-09-27） | 1,177.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-176) |
| Inventories | FY2026（2026-09-27） | 2,243.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-178) |
| Prepaid expenses and other current assets | FY2026（2026-09-27） | 386.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-180) |
| Total current assets | FY2026（2026-09-27） | 7,671.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-182) |

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · supported · Original consolidated balance-sheet rows and reporting date verified.

## Q_CL_001 · What were the main components of current liabilities at the reporting date?

### 查核摘要 · Investigation Summary

**查核狀態：已回答（Answered）**

本題的保存查核需求均已獲支持。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Accounts payable | FY2026（2026-09-27） | 1,868.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-202) |
| Accrued liabilities | FY2026（2026-09-27） | 2,752.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-204) |
| Accrued payroll and benefits | FY2026（2026-09-27） | 891.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-206) |
| Current portion of operating lease liability | FY2026（2026-09-27） | 1,344.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-208) |
| Stored value card liability and current portion of deferred revenue | FY2026（2026-09-27） | 1,758.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-210) |
| Current portion of long-term debt | FY2026（2026-09-27） | 1,499.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-212) |
| Total current liabilities | FY2026（2026-09-27） | 10,113.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922426000162/sbux-20260927.htm#f-214) |

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · supported · Original consolidated balance-sheet rows and reporting date verified.
