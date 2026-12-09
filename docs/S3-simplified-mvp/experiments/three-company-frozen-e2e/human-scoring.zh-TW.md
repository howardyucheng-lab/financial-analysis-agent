# 三家 E2E 回答人工評分表（已由 ac22c780 版取代）

> 這份評分表對應 `ddeed15d…` 那一輪，已由 [ac22c780 版評分表](../three-company-bc56-e2e/human-scoring.zh-TW.md) 取代，請改在新表評分。

評分對象為凍結版 `ddeed15d…` 的正式 E2E 輸出，共 14 題。每題都附系統回答與原文連結，請直接在表格欄位填寫評分。

**欄位說明**
- **數值**：原表數字與期間是否正確。
- **引用**：每條主張引用的原文是否支持該主張。
- **覆蓋**：是否回答到題目重點，有沒有遺漏主要原因。
- **錯誤授權**：有沒有不該寫出的推論或數字。

數值、引用、覆蓋三欄填 ✓、△、✗；錯誤授權填數量。客觀原表題沒有主張時，覆蓋改評列項是否完整，引用欄填 N/A。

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
1. Management said consolidated operating income margin decreased from 17.4% in fiscal 2024 to 9.2% in fiscal 2025, a decline of about 8.2 percentage points.（reported；引用 3 筆：p0352, r003, r011）
2. Management explained that the fiscal 2025 versus fiscal 2024 decline in consolidated operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program.（reported；引用 1 筆：p0352）
3. Management said the fiscal 2025 margin decline was partially offset by lower restructuring charges and lower intangible asset impairment charges.（reported；引用 1 筆：p0352）
**原表與計算數值**：8 筆，例如 Net revenues 38,537M（2025-12-31）；Net revenues 36,441M（2024-12-31）；Net revenues YoY 5.75%（['2024-12-31', '2025-12-31']）；Operating income 3,548M（2025-12-31）…

原文與引用請見 [report.md](live-MDLZ/report.md) 和 [明細 JSON](live-MDLZ/Q_OPM_001.json)

| 數值 | 引用 | 覆蓋 | 錯誤授權 | 評語 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### MDLZ Q_REV_001｜敘事題
**題目**：How did management explain the change in revenue during the period?

**系統主張**
1. Management reported that net revenues increased by $2,096 million, or 5.8%, to $38,537 million in fiscal year 2025 from fiscal year 2024, and noted that Organic Net Revenue increased by $1,571 million, or 4.3%, to $37,946 million.（reported；引用 1 筆：p0343）
2. Management said emerging markets net revenues increased 8.5% and developed markets net revenues increased 4.0% in fiscal year 2025, with Organic Net Revenue increasing 7.2% in emerging markets and 2.5% in developed markets.（reported；引用 1 筆：p0343）
3. Management stated that the underlying changes in net revenues and Organic Net Revenue are detailed below, but the provided passage does not itself specify the detailed drivers or offsets behind the revenue change.（reported；引用 1 筆：p0343）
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

**原表與計算數值**：3 筆，例如 Cash provided by operating activities 9,290M（2025-12-31）；Cash provided by operating activities 9,346M（2024-12-31）；Cash provided by operating activities YoY -0.60%（['2024-12-31', '2025-12-31']）
**資訊缺口**：No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation of operating cash flow change, including stated drivers and offsets.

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
| MDLZ | Q_OPM_001 | 敘事題 | 3 | 8 | 0 |
| MDLZ | Q_REV_001 | 敘事題 | 3 | 3 | 0 |
| UNP | Q_CA_001 | 客觀原表題 | 0 | 6 | 0 |
| UNP | Q_CL_001 | 客觀原表題 | 0 | 3 | 0 |
| UNP | Q_NET_001 | 敘事題 | 0 | 4 | 1 |
| UNP | Q_OCF_001 | 敘事題 | 0 | 3 | 1 |
| UNP | Q_OCF_003 | 敘事題 | 0 | 0 | 2 |
| ORCL | Q_CA_001 | 客觀原表題 | 0 | 5 | 0 |
| ORCL | Q_CL_001 | 客觀原表題 | 0 | 6 | 0 |
