# S3 查核報告 · CAT

- 申報 0000018230-26-000008 · [原始申報](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm)
- 比較期 FY2024 (2024-12-31) → FY2025 (2025-12-31)

## Q_OCF_001 · How did management explain the change in operating cash flow during the period?

- 執行狀態 completed
- R1 · supported · Verified original financial rows.
- R2 · supported · Only evidence within its verified financial scope is authorized.

### Verified Findings · 已驗證財務事實

- Net cash provided by (used for) operating activities · 2025-12-31 · 11739000000 USD · [原表](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm#f-392)
- Net cash provided by (used for) operating activities · 2024-12-31 · 12035000000 USD · [原表](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm#f-393)
- Net cash provided by (used for) operating activities YoY · 2024-12-31 → 2025-12-31 · -2.459493144993768176152887412 % · [原表](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm#f-393) [原表](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm#f-392)

### Authorized Explanations · 已授權主張

- Management explained that consolidated operating cash flow for fiscal year 2025 decreased by $296 million versus fiscal year 2024, primarily due to lower profit before taxes adjusted for non-cash items, partially offset by lower cash taxes paid and changes in accrued wages, salaries, and employee benefits. · [0000018230-26-000008-live-p0323](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm)

### Structured Reconciliation · 結構化勾稽

本題無保存的勾稽結果。

### Review Observations · 人工覆核線索

- MINI R2 · supported · Management explained the operating cash flow change by citing lower working capital requirements and lower cash taxes paid, offset by lower profit before taxes, adjusted for non-cash items; a second passage gives the same type of explanation for a decrease with partial offsets.

- 待覆核 · mini · [0000018230-26-000008-live-p0342](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm) · Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Machinery, Power & Energy
  - 模型判定 · highly_relevant · direct · Explains operating cash flow change and gives drivers and offsets. 

> Net cash provided by operating activities was $12.278 billion in 2025, compared with $11.437 billion in 2024. The increase was primarily due to lower working capital requirements and lower cash taxes paid. These were partially offset by lower profit before taxes, adjusted for non-cash items. Within working capital, changes in customer advances, accounts payable, and accrued wages, salaries, and employee benefits favorably impacted cash flow, partially offset by changes in inventories and receivables.


- 待覆核 · mini · [0000018230-26-000008-live-p0323](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm) · Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Sources of funds
  - 模型判定 · highly_relevant · direct · Explains operating cash flow decrease and identifies drivers and offsets. 

> Consolidated operating cash flow for 2025 was $11.739 billion, down $296 million compared to 2024. The decrease was primarily due to lower profit before taxes, adjusted for non-cash items, partially offset by lower cash taxes paid and changes in accrued wages, salaries, and employee benefits.


- 待覆核 · scope_rejection · [0000018230-26-000008-live-p0342](https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm) · Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Machinery, Power & Energy
  - 授權限制 · different_financial_scope

> Net cash provided by operating activities was $12.278 billion in 2025, compared with $11.437 billion in 2024. The increase was primarily due to lower working capital requirements and lower cash taxes paid. These were partially offset by lower profit before taxes, adjusted for non-cash items. Within working capital, changes in customer advances, accounts payable, and accrued wages, salaries, and employee benefits favorably impacted cash flow, partially offset by changes in inventories and receivables.


### Limitations & Follow-up · 缺口與後續查核

本次保存紀錄未列出額外查核缺口。
