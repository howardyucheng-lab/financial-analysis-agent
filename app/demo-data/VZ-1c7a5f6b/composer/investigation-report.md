# S3 查核報告 · VZ

- 申報 0000732712-26-000007 · [原始申報](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm)
- 比較期 FY2024 (2024-12-31) → FY2025 (2025-12-31)

## Q_REV_001 · How did management explain the change in revenue during the period?

### 查核摘要 · Investigation Summary

**查核狀態：財務範圍待確認（Pending Financial Scope Verification）**

已找到可供覆核的候選，財務範圍尚未確認，原因暫未納入正式結論。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Total Operating Revenues | FY2025（2025-12-31） | 138,191.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-159) |
| Total Operating Revenues | FY2024（2024-12-31） | 134,788.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-160) |
| Total Operating Revenues YoY | FY2024（2024-12-31） → FY2025（2025-12-31） | 2.52 | % | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-160) [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-159) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000732712-26-000007-live-p0224](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm)

FORM 10-K → Consolidated Operating Revenues

**摘錄 1**

> Consolidated operating revenues increased during 2025 compared to 2024 primarily due to revenue increases in our Consumer segment, partially offset by revenue decreases in our Business segment.

- 判定 · MINI：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（unconfirmed_financial_scope）（摘錄 1） · 系統無法確認該摘錄所描述的營收變動原因是否適用於合併財務範圍。
- 人工覆核 · 核對摘錄前後文及原表，確認管理階層是否解釋 FY2025 相對 FY2024 的營收變動，以及說明是否涵蓋合併財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../Q_REV_001.json)

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- MINI R2 · supported · The passage gives management's explanation for consolidated operating revenues increasing in 2025 versus 2024 and states the main driver and offset.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly explains the consolidated revenue change with a principal driver and offset.；Explains the consolidated revenue change for 2025 versus 2024 only. |

## Q_NET_001 · How did management explain the change in net income during the period?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Net income attributable to parent | FY2024（2024-12-31） | 17,506.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-205) |
| Net income attributable to parent | FY2025（2025-12-31） | 17,174.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-204) |
| Net income attributable to parent change | FY2024（2024-12-31） → FY2025（2025-12-31） | -332.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-205) [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-204) |
| Net income attributable to parent change rate | FY2024（2024-12-31） → FY2025（2025-12-31） | -1.90 | % | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-205) [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-204) |

### 候選證據與人工覆核 · Candidate Evidence & Review

#### 待覆核 · [0000732712-26-000007-live-p0263](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm)

FORM 10-K → Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA

**摘錄 1**

> The changes in Consolidated Net Income, Consolidated EBITDA and Consolidated Adjusted EBITDA in the table above during 2025 compared to 2024 were primarily a result of the factors described above in connection with consolidated operating revenues and consolidated operating expenses.

- 判定 · MINI：直接支持（摘錄 1）、SOL：直接支持（摘錄 1）
- Python 授權結果 · 拒絕（accounting_basis_mismatch）（摘錄 1） · 此摘錄未獲授權。
- 人工覆核 · 回查原文，核對淨利的科目、期間及財務範圍。

檢索 15 筆，正文列出 1 筆候選。 [查看完整候選](../Q_NET_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同期間、同口徑的原始披露，確認淨利變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · unsupported · No retrieved disclosure could be confirmed for the requested financial scope. Identify management explanation that directly addresses net income change and preserve accounting scope.
- MINI R2 · supported · Management directly explained the change in consolidated net income as primarily resulting from factors described in connection with consolidated operating revenues and operating expenses.
- SOL 覆核 · supported · Passage 1 directly addresses consolidated net income for 2025 versus 2024. It identifies management’s explanation at the consolidated level but refers to an earlier discussion for the specific operating factors.

| 候選紀錄 | 階段 | 相關性 | 支持角色 | 理由與限制 |
| --- | --- | --- | --- | --- |
| 候選 1 | MINI | highly_relevant | direct | Directly explains the change in consolidated net income and links it to operating revenues and expenses.；High-level driver statement; the specific underlying factors are not in this span.；High-level explanation; does not detail the specific factors. |
| 候選 1 | SOL | — | direct | Management explicitly attributes the 2025 versus 2024 change in consolidated net income primarily to factors affecting consolidated operating revenues and expenses. |

## Q_CA_001 · What were the main components of current assets at the reporting date?

### 查核摘要 · Investigation Summary

**查核狀態：證據不足（Insufficient Evidence）**

目前可採用的證據不足以回答本題全部需求。
本次保存的檢索候選未找到可呈現的提名。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Cash and cash equivalents | FY2025（2025-12-31） | 19,048.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-270) |
| Accounts receivable, net | FY2025（2025-12-31） | 27,097.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-276) |
| Inventories | FY2025（2025-12-31） | 2,441.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-278) |
| Prepaid expenses and other | FY2025（2025-12-31） | 8,336.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-280) |
| Total current assets | FY2025（2025-12-31） | 56,922.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-282) |

### 候選證據與人工覆核 · Candidate Evidence & Review

檢索 15 筆，正文列出 0 筆候選。 [查看完整候選](../Q_CA_001.json)

### 缺口與後續查核 · Limitations & Follow-up

- 補查同一申報及相同財務期間的流動資產原表項目與數值。
- 補查同期間、同口徑的原始披露，確認流動資產變動的主要因素。

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · partial · Accounts receivable: API absent or ambiguous and existing parser fallback unavailable or inconsistent; Less Allowance for credit losses: API absent or ambiguous and existing parser fallback unavailable or inconsistent; API absent or ambiguous and existing parser fallback unavailable or inconsistent
- R2 · unsupported · The evidence retrieved so far is insufficient to confirm this requirement. Confirm the evidence refers to the consolidated balance sheet and correct reporting date.

## Q_CL_001 · What were the main components of current liabilities at the reporting date?

### 查核摘要 · Investigation Summary

**查核狀態：已回答（Answered）**

本題的保存查核需求均已獲支持。

### 已驗證財務事實 · Verified Findings

| 項目 | 財務期間 | 數值 | 單位 | 來源 |
| --- | --- | ---: | --- | --- |
| Debt maturing within one year | FY2025（2025-12-31） | 18,618.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-304) |
| Accounts payable and accrued liabilities | FY2025（2025-12-31） | 24,981.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-306) |
| Current operating lease liabilities | FY2025（2025-12-31） | 4,542.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-308) |
| Other current liabilities | FY2025（2025-12-31） | 14,229.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-310) |
| Total current liabilities | FY2025（2025-12-31） | 62,370.00 | USD million | [原表](https://www.sec.gov/Archives/edgar/data/732712/000073271226000007/vz-20251231.htm#f-312) |

### 技術判定紀錄 · Technical Details

- 執行狀態 · completed
- R1 · supported · Verified original financial rows.
- R2 · supported · Original consolidated balance-sheet rows and reporting date verified.
