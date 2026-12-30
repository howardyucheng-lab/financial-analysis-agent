# S3 查核報告 · NVDA

- 申報 0001045810-24-000029 · [原始申報](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)
- 比較期 FY2023 (2023-01-29) → FY2024 (2024-01-28)

## Q_NET_001 · How did management explain the change in net income during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net income attributable to parent | FY2023（2023-01-29） | 4,368.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-92) |
| Net income attributable to parent | FY2024（2024-01-28） | 29,760.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-91) |
| Net income attributable to parent change | FY2023（2023-01-29） → FY2024（2024-01-28） | 25,392.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-92) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-91) |
| Net income attributable to parent change rate | FY2023（2023-01-29） → FY2024（2024-01-28） | 581.32 | % | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-92) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-91) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 背景線索 · [0001045810-24-000029-live-p0381](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

Item 7. MD&A → Fiscal Year 2024 Summary

**摘錄 1**

> Gross margin increased in fiscal year 2024, primarily driven by Data Center revenue growth and lower net inventory provisions as a percentage of revenue.

- 判定 · LUNA：背景（摘錄 1）
- 此摘錄可供定位相關章節，本次保存結果未認定它能解釋所問變動。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../Q_NET_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認淨利變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.
- LUNA R2 · unsupported · No passage directly explains the change in net income while preserving its accounting scope.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | LUNA | context | context | Explains gross-margin improvement, not net income change.；No direct net-income discussion. |

## Q_OCF_001 · How did management explain the change in operating cash flow during the period?

### 查核摘要 · Investigation Summary

**查核狀態：部分回答（Partially Answered）**

已核對部分需求，其他查核缺口仍列在下方。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net cash provided by operating activities | FY2024（2024-01-28） | 28,090.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-336) |
| Net cash provided by operating activities | FY2023（2023-01-29） | 5,641.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-337) |
| Net cash provided by operating activities YoY | FY2023（2023-01-29） → FY2024（2024-01-28） | 397.96 | % | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-337) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-336) |

### 已授權解釋 · Authorized Explanations

- Management said operating cash flow increased in fiscal 2024 compared with fiscal 2023 due to growth in revenue. · [0001045810-24-000029-live-p0429](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

### 缺口與後續查核 · Limitations & Follow-up

- 查閱同期間的管理階層說明，釐清已呈現證據尚未支持的營業現金流變動部分。
- The available evidence assessment is partial: it does not fully confirm all stated drivers and offsets behind the change. The nearby disclosure about early customer payments is not explicitly linked to the operating cash flow change.

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · partial · Only evidence within its verified financial scope is authorized. The evidence retrieved so far is insufficient to fully confirm this requirement.
- LUNA R2 · partial · Management attributes the operating cash flow increase to revenue growth, but no offset is stated.
- SOL 覆核 · partial · The filing identifies revenue growth as a driver of the increase in net cash provided by operating activities but does not state an offset for that change.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | LUNA | highly_relevant | partial | Directly explains the operating cash flow increase and identifies revenue growth as the driver.；Identifies the driver of the increase but states no offset.；Does not state an offset. |
| 候選 1 | SOL | — | partial | Management explicitly attributes the fiscal 2024 increase over fiscal 2023 to revenue growth. The adjacent disclosure about early customer payments describes accounts receivable without explicitly linking those payments to the operating cash flow change. |

## Q_OCF_003 · What were the principal reconciliation items between net income and operating cash flow during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 結構化勾稽 · Structured Reconciliation


### 缺口與後續查核 · Limitations & Follow-up

- 補查同一申報及相同財務期間的營業現金流原表項目與數值。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · not_evaluated · Row 11 has an ambiguous rendered value.
- R2 · not_evaluated · Row 11 has an ambiguous rendered value.

## Q_AR_001 · How did management explain the change in receivables during the period?

### 查核摘要 · Investigation Summary

**查核狀態：部分回答（Partially Answered）**

已核對部分需求，其他查核缺口仍列在下方。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Accounts receivable, net | FY2023（2023-01-29） | 3,827.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-138) |
| Accounts receivable, net | FY2024（2024-01-28） | 9,999.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-137) |
| Accounts receivable, net change | FY2023（2023-01-29） → FY2024（2024-01-28） | 6,172.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-138) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-137) |
| Accounts receivable, net change rate | FY2023（2023-01-29） → FY2024（2024-01-28） | 161.28 | % | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-138) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-137) |

### 已授權解釋 · Authorized Explanations

- For fiscal 2024, management said the accounts receivable balance reflected $557 million from customer payments received ahead of their invoice due dates. The disclosure identifies a factor affecting the balance, but does not quantify its contribution to the year-over-year change. · [0001045810-24-000029-live-p0429](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

### 缺口與後續查核 · Limitations & Follow-up

- 查閱同期間的管理階層說明，釐清已呈現證據尚未支持的本題財務指標變動部分。
- The available management disclosure is insufficient to fully explain the change in receivables during the period; no other authorized explanation for the change is provided.

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · partial · Only evidence within its verified financial scope is authorized. The evidence retrieved so far is insufficient to fully confirm this requirement.
- LUNA R2 · partial · Management states that the fiscal 2024 receivables balance included $557 million from early customer payments, but does not directly explain a change in receivables between periods.
- SOL 覆核 · partial · The filing identifies one factor affecting the fiscal 2024 accounts receivable balance but does not fully explain how the balance changed from fiscal 2023.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | LUNA | highly_relevant | partial | Mentions the receivables balance and explains its fiscal 2024 composition.；Describes the fiscal 2024 balance, not a period-to-period change.；Does not compare receivables across periods or directly explain a change. |
| 候選 1 | SOL | — | partial | Management identifies $557 million in early customer payments as a factor affecting the fiscal 2024 receivables balance itself, but does not quantify its contribution to the year-over-year change. |

## Q_REV_001 · How did management explain the change in revenue during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Revenue | FY2024（2024-01-28） | 60,922.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-49) |
| Revenue | FY2023（2023-01-29） | 26,974.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-50) |
| Revenue YoY | FY2023（2023-01-29） → FY2024（2024-01-28） | 125.85 | % | [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-50) [原表](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm#f-49) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0001045810-24-000029-live-p0678](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

Item 15. Exhibit and Financial Statement Schedules → Notes to the Consolidated Financial Statements

**摘錄 1**

> The increase in revenue to the United States for fiscal year 2024 was primarily due to higher U.S.-based Compute & Networking segment demand.

- 判定 · LUNA：部分支持（摘錄 1）、SOL：無支持（摘錄 1）
- 目前未保存此提名的正式授權結果。
- 人工覆核 · 確認摘錄是否支持同期間、同口徑的營收變動。

#### 待覆核 · [0001045810-24-000029-live-p0378](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

Item 7. MD&A → Fiscal Year 2024 Summary

**摘錄 1**

> Gaming revenue for fiscal year 2024 was up 15%. The increase reflects higher sell-in to partners following the normalization of channel inventory levels and growing demand.

- 判定 · LUNA：部分支持（摘錄 1）、SOL：無支持（摘錄 1）
- 目前未保存此提名的正式授權結果。
- 人工覆核 · 確認摘錄是否支持同期間、同口徑的營收變動。

#### 待覆核 · [0001045810-24-000029-live-p0380](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

Item 7. MD&A → Fiscal Year 2024 Summary

**摘錄 1**

> Automotive revenue for the fiscal year 2024 was up 21%. The increase primarily reflected growth in self-driving platforms.

- 判定 · LUNA：部分支持（摘錄 1）、SOL：無支持（摘錄 1）
- 目前未保存此提名的正式授權結果。
- 人工覆核 · 確認摘錄是否支持同期間、同口徑的營收變動。

#### 背景線索 · [0001045810-24-000029-live-p0376](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm)

Item 7. MD&A → Fiscal Year 2024 Summary

**摘錄 1**

> Revenue for fiscal year 2024 was $60.9 billion, up 126% from a year ago.

- 判定 · SOL：無支持（摘錄 1）
- 此摘錄可供定位相關章節，本次保存結果未認定它能解釋所問變動。

檢索 15 筆，正文列出 4 筆候選。 [查看完整候選](../Q_REV_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認營收變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- LUNA R2 · partial · Disclosures explain growth in U.S. revenue and in Gaming and Automotive, but do not explain the overall consolidated revenue change or provide its material drivers and offsets.
- SOL 覆核 · unresolved · The passages quantify the fiscal 2024 consolidated net revenue increase over fiscal 2023, but none explicitly explains any part of that increase. The causal disclosures address other measures or narrower revenue scopes, so the material drivers and offsets for the consolidated change remain unresolved.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | LUNA | highly_relevant | partial | Provides a cause for the increase in U.S. revenue, a component of consolidated revenue.；Explains only the U.S. revenue increase, not the consolidated change or its magnitude.；Does not explain the overall consolidated revenue change or quantify this driver's contribution. |
| 候選 1 | SOL | — | none | The stated cause explains U.S. revenue growth and is not explicitly linked to the change in consolidated net revenue. |
| 候選 2 | LUNA | highly_relevant | partial | Explains Gaming revenue growth through higher sell-in and growing demand.；Segment-specific; does not quantify its contribution to consolidated revenue change. |
| 候選 2 | SOL | — | none | The explanation applies to Gaming revenue, not to the change in consolidated net revenue. |
| 候選 3 | LUNA | highly_relevant | partial | Explains Automotive revenue growth through growth in self-driving platforms.；Segment-specific; does not quantify its contribution to consolidated revenue change. |
| 候選 3 | SOL | — | none | The explanation applies to Automotive revenue, not to the change in consolidated net revenue. |
| 候選 4 | SOL | — | none | Reports the consolidated revenue increase but does not explain it. |
| 候選 5 | SOL | — | none | The stated drivers explain the increase in gross margin, not the change in consolidated net revenue. |
| 候選 6 | SOL | — | none | Revenue growth is cited as a cause of higher operating cash flow; the passage does not explain what caused revenue to grow. |
| 候選 7 | SOL | — | none | The explanation is for the gross margin percentage, not the consolidated net revenue amount. |
