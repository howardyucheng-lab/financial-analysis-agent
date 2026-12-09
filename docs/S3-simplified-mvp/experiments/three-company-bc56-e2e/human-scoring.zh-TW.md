# 三家 E2E 回答人工評分表（runtime `ac22c780…`）

評分對象為凍結版 `ac22c780…` 的正式 E2E 輸出，共 14 題。這份評分表取代 `ddeed15d…` 那一版。每題都附系統回答與原文連結，請直接在表格欄位填寫評分。

**欄位說明**
- **數值**：原表數字與期間是否正確。
- **引用**：每條主張引用的原文是否支持該主張。
- **覆蓋**：是否回答到題目重點，有沒有遺漏主要原因。
- **錯誤授權**：有沒有不該寫出的推論或數字。

數值、引用、覆蓋三欄填 ✓、△、✗；錯誤授權填數量。客觀原表題沒有主張時，覆蓋改評列項是否完整，引用欄填 N/A。

## 評分結果（專案開發者，2026-12-09）

| 公司 | 題目 | 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
|---|---|---|---|---|---:|---|
| MDLZ | Q_CA_001 | ✓ | N/A | ✓ | 0 | 五項加總12,951M，與總額一致。 |
| MDLZ | Q_CL_001 | ✓ | N/A | ✓ | 0 | 六項加總21,864M，與總額一致。 |
| MDLZ | Q_NET_001 | ✓ | N/A | ✗ | 0 | 4,611→2,451M；p0354只給淨利變動，p0340是EPS原因，不能直接等同淨利；p0347–353提供可供分析的組成因素，未證實有完整直接淨利歸因。 |
| MDLZ | Q_NPM_001 | ✓ | N/A | ✗ | 0 | 12.65%→6.36%，下降6.29pp；營業利益率原因不能直接當淨利率原因。未證實有直接淨利率揭露。 |
| MDLZ | Q_OPI_001 | ✓ | N/A | ✗ | 0 | p0347引出原因，p0349–351與原表橋接提供價格、投入成本、量組合、SG&A及匯率因素；確有證據缺口。 |
| MDLZ | Q_OPM_001 | ✓ | ✓ | ✓ | 0 | p0352支持兩條主張，17.4→9.2%；主要因素與抵銷完整。調整後利益率的細項可補充，非必要。 |
| MDLZ | Q_REV_001 | ✓ | ✓ | ✓ | 0 | p0338支持價格、Evirth、匯率、量組合及經銷協議抵銷；p0343支持2,096M及5.8%。p0345–346有更細量化但非題目必要。 |
| UNP | Q_CA_001 | ✓ | N/A | ✓ | 0 | 五項加總4,555M。 |
| UNP | Q_CL_001 | ✓ | N/A | ✓ | 0 | 3,494+1,520=5,014M。 |
| UNP | Q_NET_001 | ✓ | N/A | ✗ | 0 | 6,747→7,138M；p0211整體經營因素，p0236–238其他收入、利息、稅費可供橋接；不應直接當完整淨利歸因。 |
| UNP | Q_OCF_001 | ✓ | ✓ | △ | 0 | p0265直接支持付稅時點及購買稅額抵減；p0212另揭露H.R.1及恢復100% bonus depreciation正面影響約300M，p0266亦支持，未呈現重要抵銷背景。若判準僅要求直接下降原因，可評✓，本稿採完整重要因素口徑。 |
| UNP | Q_OCF_003 | N/A | N/A | ✗ | 0 | 無數值輸出；原合併現金流量表明確列出調節項，屬結構化擷取缺口。 |
| ORCL | Q_CA_001 | ✓ | N/A | ✓ | 0 | 四項加總24,579M。 |
| ORCL | Q_CL_001 | ✓ | N/A | ✓ | 0 | 五項加總32,643M。 |

[機器可讀版](human-scores.json)。以下為評分時參考的逐題內容。

## MDLZ

### MDLZ Q_CA_001｜客觀原表題
**題目**：What were the main components of current assets at the reporting date?

**原表與計算數值**：6 筆，例如 Cash and cash equivalents 2,125M（2025-12-31）；Trade receivables, less allowance ($ 35 and $ 37 , respectively) 3,903M（2025-12-31）；Other receivables, less allowance ($ 35 and $ 37 , respectively) 955M（2025-12-31）；Inventories 4,419M（2025-12-31）…

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_CA_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_CL_001｜客觀原表題
**題目**：What were the main components of current liabilities at the reporting date?

**原表與計算數值**：7 筆，例如 Short-term borrowings 2,688M（2025-12-31）；Current portion of long-term debt 1,295M（2025-12-31）；Accounts payable 10,139M（2025-12-31）；Accrued marketing 2,787M（2025-12-31）…

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_CL_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_NET_001｜敘事題
**題目**：How did management explain the change in net income during the period?

**原表與計算數值**：4 筆，例如 Net income attributable to parent 4,611M（2024-12-31）；Net income attributable to parent 2,451M（2025-12-31）；Net income attributable to parent change -2,160M（['2024-12-31', '2025-12-31']）；Net income attributable to parent change rate -46.84%（['2024-12-31', '2025-12-31']）
**資訊缺口**：The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_NET_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_NPM_001｜敘事題
**題目**：How did management explain the change in net margin during the period?

**原表與計算數值**：7 筆，例如 Net income attributable to parent 4,611M（2024-12-31）；Net income attributable to parent 2,451M（2025-12-31）；Revenue 36,441M（2024-12-31）；Revenue 38,537M（2025-12-31）…
**資訊缺口**：The evidence retrieved so far is insufficient to confirm this requirement. Identify evidence that specifically addresses net margin or its calculation inputs; operating margin evidence alone is insufficient.

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_NPM_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_OPI_001｜敘事題
**題目**：How did management explain the change in operating income during the period?

**原表與計算數值**：4 筆，例如 Operating income 6,345M（2024-12-31）；Operating income 3,548M（2025-12-31）；Operating income change -2,797M（['2024-12-31', '2025-12-31']）；Operating income change rate -44.08%（['2024-12-31', '2025-12-31']）
**資訊缺口**：The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation of consolidated operating income change and distinguish segment-only drivers.

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_OPI_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_OPM_001｜敘事題
**題目**：How did management explain the change in operating margin during the period?

**系統主張**
1. Management said consolidated operating margin decreased from 17.4% in fiscal 2024 to 9.2% in fiscal 2025, a decline of about 8.2 percentage points.（reported；引用 3 筆：p0352, r003, r011）
2. Management explained that the fiscal 2025 decrease in consolidated operating margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program, partially offset by lower restructuring charges and lower intangible asset impairment charges.（reported；引用 1 筆：p0352）
**獲授權原文段落**：p0352（explicit_consolidated）
**原表與計算數值**：8 筆，例如 Net revenues 38,537M（2025-12-31）；Net revenues 36,441M（2024-12-31）；Net revenues YoY 5.75%（['2024-12-31', '2025-12-31']）；Operating income 3,548M（2025-12-31）…

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_OPM_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_REV_001｜敘事題
**題目**：How did management explain the change in revenue during the period?

**系統主張**
1. Management said net revenues increased in 2025, driven by higher net pricing, incremental net revenue from the November 1, 2024 acquisition of Evirth, and favorable currency-related items, partially offset by unfavorable volume/mix and lapping prior-year net revenue from a short-term distributor agreement related to the sale of the developed market gum business.（reported；引用 1 筆：p0338）
2. Management reported that net revenues increased by $2,096 million, or 5.8%, to $38,537 million in fiscal 2025.（reported；引用 2 筆：p0343, r003）
**獲授權原文段落**：p0338（company_level_section）、p0343（explicit_consolidated）
**原表與計算數值**：3 筆，例如 Net revenues 38,537M（2025-12-31）；Net revenues 36,441M（2024-12-31）；Net revenues YoY 5.75%（['2024-12-31', '2025-12-31']）

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_REV_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## UNP

### UNP Q_CA_001｜客觀原表題
**題目**：What were the main components of current assets at the reporting date?

**原表與計算數值**：6 筆，例如 Cash and cash equivalents 1,266M（2025-12-31）；Short-term investments (Note 13) 250M（2025-12-31）；Accounts receivable, net (Note 10) 1,860M（2025-12-31）；Materials and supplies 787M（2025-12-31）…

原文與引用請見 [report.md](live-UNP/report.md) 和 [明細 JSON](live-UNP/Q_CA_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### UNP Q_CL_001｜客觀原表題
**題目**：What were the main components of current liabilities at the reporting date?

**原表與計算數值**：3 筆，例如 Accounts payable and other current liabilities (Note 12) 3,494M（2025-12-31）；Debt due within one year (Note 14) 1,520M（2025-12-31）；Total current liabilities 5,014M（2025-12-31）

原文與引用請見 [report.md](live-UNP/report.md) 和 [明細 JSON](live-UNP/Q_CL_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### UNP Q_NET_001｜敘事題
**題目**：How did management explain the change in net income during the period?

**原表與計算數值**：4 筆，例如 Net income attributable to parent 6,747M（2024-12-31）；Net income attributable to parent 7,138M（2025-12-31）；Net income attributable to parent change 391M（['2024-12-31', '2025-12-31']）；Net income attributable to parent change rate 5.80%（['2024-12-31', '2025-12-31']）
**資訊缺口**：The evidence retrieved so far is insufficient to confirm this requirement. Identify management explanation that directly addresses net income change and preserve accounting scope.

原文與引用請見 [report.md](live-UNP/report.md) 和 [明細 JSON](live-UNP/Q_NET_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### UNP Q_OCF_001｜敘事題
**題目**：How did management explain the change in operating cash flow during the period?

**系統主張**
1. Management said cash provided by operating activities decreased in fiscal 2025 compared to fiscal 2024 due to the timing of payments to taxing authorities and purchased tax credits.（reported；引用 1 筆：p0265）
**獲授權原文段落**：p0265（company_level_section）
**原表與計算數值**：3 筆，例如 Cash provided by operating activities 9,290M（2025-12-31）；Cash provided by operating activities 9,346M（2024-12-31）；Cash provided by operating activities YoY -0.60%（['2024-12-31', '2025-12-31']）

原文與引用請見 [report.md](live-UNP/report.md) 和 [明細 JSON](live-UNP/Q_OCF_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### UNP Q_OCF_003｜敘事題
**題目**：What were the principal reconciliation items between net income and operating cash flow during the period?

**資訊缺口**：Consolidated net income and OCF rows cannot be uniquely located.；Consolidated net income and OCF rows cannot be uniquely located.

原文與引用請見 [report.md](live-UNP/report.md) 和 [明細 JSON](live-UNP/Q_OCF_003.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## ORCL

### ORCL Q_CA_001｜客觀原表題
**題目**：What were the main components of current assets at the reporting date?

**原表與計算數值**：5 筆，例如 Cash and cash equivalents 10,786M（2025-05-31）；Marketable securities 417M（2025-05-31）；Trade receivables, net of allowances for credit losses of $ 557 and $ 485 as of May 31, 2025 and May 31, 2024, respectively 8,558M（2025-05-31）；Prepaid expenses and other current assets 4,818M（2025-05-31）…

原文與引用請見 [report.md](live-ORCL/report.md) 和 [明細 JSON](live-ORCL/Q_CA_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### ORCL Q_CL_001｜客觀原表題
**題目**：What were the main components of current liabilities at the reporting date?

**原表與計算數值**：6 筆，例如 Notes payable and other borrowings, current 7,271M（2025-05-31）；Accounts payable 5,113M（2025-05-31）；Accrued compensation and related benefits 2,243M（2025-05-31）；Deferred revenues 9,387M（2025-05-31）…

原文與引用請見 [report.md](live-ORCL/report.md) 和 [明細 JSON](live-ORCL/Q_CL_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## 題目總覽

| 公司 | 題目 | 類型 | 主張數 | 數值筆數 | 資訊缺口 |
| --- | --- | --- | --- | --- | --- |
| MDLZ | Q_CA_001 | 客觀原表題 | 0 | 6 | 0 |
| MDLZ | Q_CL_001 | 客觀原表題 | 0 | 7 | 0 |
| MDLZ | Q_NET_001 | 敘事題 | 0 | 4 | 1 |
| MDLZ | Q_NPM_001 | 敘事題 | 0 | 7 | 1 |
| MDLZ | Q_OPI_001 | 敘事題 | 0 | 4 | 1 |
| MDLZ | Q_OPM_001 | 敘事題 | 2 | 8 | 0 |
| MDLZ | Q_REV_001 | 敘事題 | 2 | 3 | 0 |
| UNP | Q_CA_001 | 客觀原表題 | 0 | 6 | 0 |
| UNP | Q_CL_001 | 客觀原表題 | 0 | 3 | 0 |
| UNP | Q_NET_001 | 敘事題 | 0 | 4 | 1 |
| UNP | Q_OCF_001 | 敘事題 | 1 | 3 | 0 |
| UNP | Q_OCF_003 | 敘事題 | 0 | 0 | 2 |
| ORCL | Q_CA_001 | 客觀原表題 | 0 | 5 | 0 |
| ORCL | Q_CL_001 | 客觀原表題 | 0 | 6 | 0 |
