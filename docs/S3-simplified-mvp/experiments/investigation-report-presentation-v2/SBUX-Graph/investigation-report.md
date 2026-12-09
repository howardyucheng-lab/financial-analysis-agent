# S3 查核報告 · SBUX

- 申報 0000829224-25-000114 · [原始申報](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)
- 比較期 FY2024 (2024-09-29) → FY2025 (2025-09-28)

## Q_OPM_001 · How did management explain the change in operating margin during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Total net revenues | FY2025（2025-09-28） | 37,184.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Total net revenues | FY2024（2024-09-29） | 36,176.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) |
| Total net revenues YoY | FY2024（2024-09-29） → FY2025（2025-09-28） | 2.79 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Operating income | FY2025（2025-09-28） | 2,936.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) |
| Operating income | FY2024（2024-09-29） | 5,408.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) |
| Operating margin | FY2024（2024-09-29） | 14.95 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) |
| Operating margin | FY2025（2025-09-28） | 7.90 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) |
| Operating margin change | FY2024（2024-09-29） → FY2025（2025-09-28） | -7.05 | percentage points | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0273](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → Financial Highlights

**摘錄 1**

> Operating margin contraction of 710 basis points was primarily due to restructuring costs associated with the closure of coffeehouses and simplification of our support organization (approximately 240 basis points), deleverage (approximately 210 basis points), investments in support of “Back to Starbucks,” which were largely in labor hours (approximately 130 basis points), and inflation (approximately 80 basis points).

**摘錄 2**

> Fiscal 2025 operating margin was 7.9% compared to 15.0% in fiscal 2024. Operating margin contraction of 710 basis points was primarily due to restructuring costs associated with the closure of coffeehouses and simplification of our support organization (approximately 240 basis points), deleverage (approximately 210 basis points), investments in support of “Back to Starbucks,” which were largely in labor hours (approximately 130 basis points), and inflation (approximately 80 basis points).

- 判定 · MINI：直接支持（摘錄 1）、SOL：直接支持（摘錄 2）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 2） · 系統無法確認該摘錄所描述的營業利益率變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營業利益率變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_OPM_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of consolidated operating margin drivers and preserve basis-point scope.
- MINI R2 · supported · Passage 3 directly explains consolidated operating margin contraction with basis-point drivers.
- SOL 覆核 · supported · Passage 3 directly explains the 710-basis-point consolidated decline. The listed contributions are approximate and describe the primary drivers, not a full reconciliation.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly explains consolidated operating margin contraction with drivers and basis points.；Consolidated basis-point explanation only; does not include any offset beyond the stated drivers.；Matches the requested consolidated scope. |
| 候選 1 | SOL | — | direct | Management identifies the primary drivers of the fiscal 2025 versus fiscal 2024 consolidated operating margin contraction and gives each driver's approximate contribution in basis points. |

## Q_NPM_001 · How did management explain the change in net margin during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net income attributable to parent | FY2024（2024-09-29） | 3,760.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) |
| Net income attributable to parent | FY2025（2025-09-28） | 1,856.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) |
| Revenue | FY2024（2024-09-29） | 36,176.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) |
| Revenue | FY2025（2025-09-28） | 37,184.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Net margin attributable to parent | FY2024（2024-09-29） | 10.40 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Net margin attributable to parent | FY2025（2025-09-28） | 4.99 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Net margin change | FY2024（2024-09-29） → FY2025（2025-09-28） | -5.40 | percentage points | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0273](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → Financial Highlights

**摘錄 1**

> Consolidated operating income decreased to $2.9 billion in fiscal 2025 compared to $5.4 billion in fiscal 2024. Fiscal 2025 operating margin was 7.9% compared to 15.0% in fiscal 2024. Operating margin contraction of 710 basis points was primarily due to restructuring costs associated with the closure of coffeehouses and simplification of our support organization (approximately 240 basis points), deleverage (approximately 210 basis points), investments in support of “Back to Starbucks,” which were largely in labor hours (approximately 130 basis points), and inflation (approximately 80 basis points).

- 判定 · MINI：部分支持（摘錄 1）
- 目前未保存此提名的正式授權結果。
- 人工覆核 · 確認摘錄是否支持同期間、同口徑的淨利率變動。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_NPM_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認淨利率變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify evidence that specifically addresses net margin or its calculation inputs; operating margin evidence alone is insufficient.
- MINI R2 · unsupported · The passages provide operating margin and related operating drivers, but no evidence specifically addresses net margin or its calculation inputs.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | partial | Directly addresses consolidated operating income and operating margin change with causes, which are the closest available calculation inputs, though not net margin specifically.；Addresses operating margin, not net margin.；Operating margin, not net margin. |

## Q_REV_001 · How did management explain the change in revenue during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Total net revenues | FY2025（2025-09-28） | 37,184.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |
| Total net revenues | FY2024（2024-09-29） | 36,176.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) |
| Total net revenues YoY | FY2024（2024-09-29） → FY2025（2025-09-28） | 2.79 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-61) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-60) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0272](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → Financial Highlights

**摘錄 1**

> Total net revenues increased 3% to $37.2 billion in fiscal 2025 compared to $36.2 billion in fiscal 2024.

- 判定 · MINI：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營收變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營收變動，以及說明是否涵蓋合併財務範圍。

#### 待覆核 · [0000829224-25-000114-live-p0295](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024 → Segment Information

**摘錄 1**

> North America total net revenues for fiscal 2025 increased $364 million, or 1%, primarily driven by net new company-operated store growth of 4%, or 441 stores over the past 12 months ($980 million), prior to the 584 restructuring closures late in the fourth quarter of fiscal 2025. This growth was partially offset by a 2% decline in comparable store sales ($419 million) driven by a 4% decline in comparable transactions, partially offset by a 2% increase in average ticket, primarily due to annualization of prior year pricing. Also contributing were lower product and equipment sales to, and royalty revenues from, our licensees ($143 million) and the impact of unfavorable foreign currency translation ($42 million).

- 判定 · MINI：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營收變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營收變動，以及說明是否涵蓋合併財務範圍。

#### 待覆核 · [0000829224-25-000114-live-p0266](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → Overview

**摘錄 1**

> For both the North America segment and U.S. market, revenue increased 1% in fiscal 2025 compared to fiscal 2024, primarily driven by net new company-operated store growth of 4%, or 441 stores, over the past 12 months, prior to the 584 North America restructuring closures late in the fourth quarter of fiscal 2025. This growth was partially offset by a 2% decline in comparable store sales. Comparable transactions declined 4%, partially offset by average ticket growth of 2%, primarily driven by annualization of pricing in the current year. Also contributing were lower product and equipment sales to, and royalty revenues from, our licensees.

- 判定 · MINI：部分支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營收變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營收變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 3 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_REV_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- MINI R2 · supported · Management disclosed the consolidated revenue increase and explained key drivers and offsets, with segment detail reinforcing the revenue discussion.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | States the consolidated revenue change between fiscal 2025 and 2024. |
| 候選 2 | MINI | highly_relevant | direct | Explains North America revenue increase with drivers and offsets, including store growth, comparable sales decline, other revenue declines, and FX. |
| 候選 3 | MINI | highly_relevant | partial | Explains revenue increase for North America and U.S. market with drivers and offsets.；Segment-specific, not consolidated. |

## Q_OPI_001 · How did management explain the change in operating income during the period?

### 查核摘要 · Investigation Summary

**查核狀態：部分回答（Partially Answered）**

已核對部分需求，其他查核缺口仍列在下方。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Operating income | FY2024（2024-09-29） | 5,408.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) |
| Operating income | FY2025（2025-09-28） | 2,936.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) |
| Operating income change | FY2024（2024-09-29） → FY2025（2025-09-28） | -2,472.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) |
| Operating income change rate | FY2024（2024-09-29） → FY2025（2025-09-28） | -45.71 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) |

### 已授權解釋 · Authorized Explanations

- Management reported that consolidated operating income decreased to $2.9 billion in fiscal 2025 from $5.4 billion in fiscal 2024. · [0000829224-25-000114-live-p0273](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm) [0000829224-25-000114-f-90](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-90) [0000829224-25-000114-f-91](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-91)

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0298](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024 → Segment Information

**摘錄 1**

> International operating income for fiscal 2025 decreased 9% to $950 million, compared to $1.0 billion in fiscal 2024. Operating margin contracted 210 basis points, to 12.1% , primarily due to increased promotional activity (approximately 170 basis points) and restructuring and impairment costs associated with the closure of coffeehouses and simplification of our support organization (approximately 110 basis points).

- 判定 · MINI：部分支持（摘錄 1）、SOL：部分支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營業利益變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營業利益變動，以及說明是否涵蓋合併財務範圍。

#### 待覆核 · [0000829224-25-000114-live-p0302](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024 → Segment Information

**摘錄 1**

> Corporate and Other operating loss increased 7% to $2.1 billion for fiscal 2025 compared to $1.9 billion for fiscal 2024, largely due to costs associated with the restructuring of our support organization, primarily severance costs.

- 判定 · MINI：部分支持（摘錄 1）、SOL：部分支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營業利益變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營業利益變動，以及說明是否涵蓋合併財務範圍。

#### 待覆核 · [0000829224-25-000114-live-p0296](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024 → Segment Information

**摘錄 1**

> North America operating income for fiscal 2025 decreased 41% to $3.2 billion, compared to $5.4 billion in fiscal 2024. Operating margin contracted 830 basis points to 11.5%, primarily driven by deleverage (approximately 310 basis points) restructuring costs associated with the closure of coffeehouses and simplification of our support organization (approximately 240 basis points) and investments in support of “Back to Starbucks,” which were largely in labor hours (approximately 180 basis points).

- 判定 · MINI：部分支持（摘錄 1）、SOL：部分支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營業利益變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營業利益變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 3 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_OPI_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- The available management discussion passage is authorized only for consolidated operating margin, not for a full explanation of the dollar change in consolidated operating income. It does state that fiscal 2025 operating margin contraction was primarily due to restructuring costs tied to coffeehouse closures and support-organization simplification, deleverage, investments in Back to Starbucks largely in labor hours, and inflation, but this is not explicitly a management explanation of the operating income dollar decline.

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · partial · Only evidence within its verified financial scope is authorized. The evidence retrieved so far is insufficient to fully confirm this requirement.
- MINI R2 · partial · The passages include a direct management explanation for consolidated operating income change in p7, while p2, p5, and p13 provide segment-only drivers that should be distinguished from the consolidated explanation.
- SOL 覆核 · partial · The filing reports the fiscal 2025 versus fiscal 2024 consolidated operating income decline and distinguishes consolidated margin drivers from segment and Corporate and Other drivers. It does not explicitly explain the dollar change in consolidated operating income.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly states consolidated operating income decreased and explains the operating margin contraction with multiple drivers.；Explains operating margin contraction rather than a separate operating-income bridge.；Explains margin contraction as the basis for the operating income change; not a separate quantified operating income bridge. |
| 候選 1 | SOL | — | partial | Reports the consolidated operating income decline, but explicitly attributes the listed drivers to margin contraction, not to the dollar decline in operating income. |
| 候選 2 | MINI | highly_relevant | partial | Explains a segment operating income change with drivers, but it is International segment-only and not the consolidated result.；Segment-only; not consolidated operating income.；Segment-only explanation. |
| 候選 2 | SOL | — | partial | Identifies promotion and restructuring and impairment as drivers of International segment margin, not of consolidated operating income. |
| 候選 3 | MINI | highly_relevant | partial | Explains Corporate and Other operating loss change and attributes it to restructuring costs, but this is segment-related rather than consolidated operating income.；Corporate and Other only; not consolidated operating income.；Segment/Corporate and Other only. |
| 候選 3 | SOL | — | partial | Explicitly attributes the increase in the Corporate and Other operating loss to restructuring, primarily severance. This attribution is limited to Corporate and Other. |
| 候選 4 | MINI | highly_relevant | partial | Explains North America segment operating income change with drivers, but this is segment-only rather than consolidated.；Segment-only; not consolidated operating income.；Segment-only explanation. |
| 候選 4 | SOL | — | partial | Identifies deleverage, restructuring, and largely labor-related investment as drivers of North America segment margin, not of consolidated operating income. |

## Q_NET_001 · How did management explain the change in net income during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net income attributable to parent | FY2024（2024-09-29） | 3,760.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) |
| Net income attributable to parent | FY2025（2025-09-28） | 1,856.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) |
| Net income attributable to parent change | FY2024（2024-09-29） → FY2025（2025-09-28） | -1,904.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) |
| Net income attributable to parent change rate | FY2024（2024-09-29） → FY2025（2025-09-28） | -50.64 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-112) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-111) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0293](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024

**摘錄 1**

> The effective tax rate for fiscal 2025 was 25.9% compared to 24.3% for fiscal 2024.The increase was primarily due to the discrete impact of changes in indefinite reinvestment assertions for certain foreign entities in the third quarter of fiscal 2025 (approximately 290 basis points), partially offset by the discrete impact of a tax status change for a certain foreign entity in the first quarter of fiscal 2025 (approximately 120 basis points).

- 判定 · MINI：部分支持（摘錄 1）、SOL：無支持（摘錄 1）
- 目前未保存此提名的正式授權結果。
- 人工覆核 · 確認摘錄是否支持同期間、同口徑的淨利變動。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_NET_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認淨利變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.
- MINI R2 · partial · Only a tax-rate explanation tied to period-over-period results is provided; there is no direct management explanation of net income change.
- SOL 覆核 · unresolved · The supplied passages cover fiscal 2025 versus fiscal 2024, but none explicitly explains any part of the change in consolidated net income.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | partial | Directly explains a year-over-year change through tax rate drivers and offsets, preserving accounting scope.；Addresses effective tax rate drivers rather than net income directly.；Explains effective tax rate, not net income itself. |
| 候選 1 | SOL | — | none | Management explains the increase in the effective tax rate but does not link it to the change in consolidated net income. |

## Q_INV_001 · How did management explain the change in inventory balances during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Inventories | FY2025（2025-09-28） | 2,185.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-177) |
| Inventories | FY2024（2024-09-29） | 1,777.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-178) |
| Inventories YoY | FY2024（2024-09-29） → FY2025（2025-09-28） | 22.97 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-178) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-177) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 背景線索 · [0000829224-25-000114-live-p0406](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 8. Financial Statements and Supplementary Data → NOTES TO CONSOLIDATED FINANCIAL STATEMENTS → Inventories

**摘錄 1**

> Inventories are stated at the lower of cost (primarily moving average cost) or net realizable value. We record inventory reserves for obsolete and slow-moving inventory and for estimated shrinkage between physical inventory counts. Inventory reserves are based on inventory obsolescence trends, historical experience, and application of the specific identification method. As of September 28, 2025, and September 29, 2024, inventory reserves were $56.6 million and $58.0 million, respectively.

- 判定 · MINI：部分支持（摘錄 1）
- 此摘錄說明存貨政策或準備，仍須找出直接連結兩期期末存貨餘額變動的原文。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_INV_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認期末存貨餘額變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify management disclosure that directly explains the change in total ending inventory, with matching period and accounting scope.
- MINI R2 · unsupported · The only inventory-related passage describes policy and reserve amounts, but it does not directly explain the change in total ending inventory for the period.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | partial | Direct inventory policy and reserve disclosure with comparative balances; addresses accounting scope and inventory reserves, though not a causal explanation of change in total ending inventory.；Policy and reserve balance disclosure, not a direct explanation of the inventory balance change.；Explains measurement and reserve basis, not the period-to-period change in total ending inventory. |

## Q_CA_001 · What were the main components of current assets at the reporting date?

### 查核摘要 · Investigation Summary

**查核狀態：已回答（Answered）**

本題的保存查核需求均已獲支持。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Cash and cash equivalents | FY2025（2025-09-28） | 3,219.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-171) |
| Short-term investments | FY2025（2025-09-28） | 247.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-173) |
| Accounts receivable, net | FY2025（2025-09-28） | 1,277.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-175) |
| Inventories | FY2025（2025-09-28） | 2,185.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-177) |
| Prepaid expenses and other current assets | FY2025（2025-09-28） | 452.20 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-179) |
| Total current assets | FY2025（2025-09-28） | 7,382.30 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-181) |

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
| Accounts payable | FY2025（2025-09-28） | 1,852.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-201) |
| Accrued liabilities | FY2025（2025-09-28） | 2,359.70 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-203) |
| Accrued payroll and benefits | FY2025（2025-09-28） | 1,093.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-205) |
| Current portion of operating lease liability | FY2025（2025-09-28） | 1,564.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-207) |
| Stored value card liability and current portion of deferred revenue | FY2025（2025-09-28） | 1,840.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-209) |
| Current portion of long-term debt | FY2025（2025-09-28） | 1,498.90 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-211) |
| Total current liabilities | FY2025（2025-09-28） | 10,210.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-213) |

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · supported · Original consolidated balance-sheet rows and reporting date verified.

## Q_INT_001 · How did management explain the change in interest expense during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Interest expense | FY2024（2024-09-29） | 562.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-97) |
| Interest expense | FY2025（2025-09-28） | 542.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-96) |
| Interest expense change | FY2024（2024-09-29） → FY2025（2025-09-28） | -19.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-97) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-96) |
| Interest expense change rate | FY2024（2024-09-29） → FY2025（2025-09-28） | -3.45 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-97) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-96) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0292](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024

**摘錄 1**

> Interest expense decreased $19 million, primarily due to savings from cross-currency interest rate hedging, partially offset by higher interest rates on refinanced long-term debt.

- 判定 · MINI：直接支持（摘錄 1）、SOL：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的利息費用變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的利息費用變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_INT_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of the interest expense change and retain its stated drivers.
- MINI R2 · supported · Management explained the interest expense change and its causes.
- SOL 覆核 · supported · Management directly explains the year-over-year change in interest expense and identifies both stated drivers.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly explains the change in interest expense and its drivers. |
| 候選 1 | SOL | — | direct | The MD&A compares fiscal 2025 with fiscal 2024 and states the amount of the decrease, the primary driver, and the partial offset. |

## Q_OCF_001 · How did management explain the change in operating cash flow during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net cash provided by operating activities | FY2025（2025-09-28） | 4,747.50 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-312) |
| Net cash provided by operating activities | FY2024（2024-09-29） | 6,095.60 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-313) |
| Net cash provided by operating activities YoY | FY2024（2024-09-29） → FY2025（2025-09-28） | -22.12 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-313) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-312) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000829224-25-000114-live-p0327](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY, AND CAPITAL RESOURCES → Cash Flows

**摘錄 1**

> Cash provided by operating activities was $4.7 billion for fiscal 2025, compared to $6.1 billion for fiscal 2024. The change was primarily due to the decrease in net earnings of $1.9 billion and a net increase of $451.2 million in inventories, which was primarily driven by green and roasted coffee, largely due to elevated coffee prices. These impacts were partially offset by a net increase of $713.2 million in loss on disposal, impairment, and accelerated amortization of assets primarily driven by restructuring costs as part of the “Back to Starbucks” strategy and a net increase in accounts payable, primarily due to payment timing.

- 判定 · MINI：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營業現金流變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營業現金流變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_OCF_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.
- MINI R2 · supported · Management directly explains the change in operating cash flow and gives the stated drivers and offsets.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Direct management explanation of the change in operating cash flow with drivers and offsets. |

## Q_DEBT_001 · How did management explain the change in long-term debt during the period?

### 查核摘要 · Investigation Summary

**查核狀態：勾稽未完成（Partial Reconciliation）**

已核對部分勾稽項目，仍有差額待釐清。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Long-term debt including current portion | FY2024（2024-09-29） | 15,568.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-212) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-216) |
| Long-term debt including current portion | FY2025（2025-09-28） | 16,074.80 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-211) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-215) |
| Change in long-term debt | FY2024（2024-09-29） → FY2025（2025-09-28） | 506.40 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-212) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-216) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-211) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-215) |
| Long-term debt YoY change | FY2024（2024-09-29） → FY2025（2025-09-28） | 3.25 | % | [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-212) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-216) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-211) [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-215) |

### 結構化勾稽 · Structured Reconciliation

- 未解釋差額 · USD million 7.90
- 發行 · USD million 1,748.50
- 償還 · USD million 1,250.00
- Net proceeds from issuance of long-term debt · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-348)
- Repayments of long-term debt · [原表](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm#f-351)

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 背景線索 · [0000829224-25-000114-live-p0315](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY, AND CAPITAL RESOURCES → Credit Facilities and Commercial Paper

**摘錄 1**

> See Note 9, Debt, to the consolidated financial statements included in Item 8 of Part II of this 10-K for details of the components of our long-term debt.

- 判定 · MINI：背景（摘錄 1）
- 此摘錄可供定位相關章節，本次保存結果未認定它能解釋所問變動。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../../sbux-final-langgraph-e2e/live-01/Q_DEBT_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認長期債務變動的主要因素。
- 逐項核對債務帳面調整及融資活動，追查上方未解釋差額。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Identify current-period long-term debt issuance proceeds and repayments with periods, units, and signs.
- R3 · partial · Preliminary residual USD 7900000. Carrying-value adjustments and financing scope require reconciliation.
- MINI R2 · unsupported · None of the passages identify current-period long-term debt issuance proceeds or repayments with periods, units, and signs.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | context | context | Points to Note 9 for debt details, but does not itself state debt issuance or repayments.；Reference only; no current-period cash movement. |
