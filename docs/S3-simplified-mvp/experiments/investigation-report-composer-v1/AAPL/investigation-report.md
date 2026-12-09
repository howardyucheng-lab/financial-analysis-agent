# S3 查核報告 · AAPL

- 申報 0000320193-25-000079 · [原始申報](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm)
- 比較期 FY2024 (2024-09-28) → FY2025 (2025-09-27)

## Q_REV_001 · How did management explain the change in revenue during the period?

- 執行狀態 completed
- R1 · supported · Verified original financial rows.
- R2 · partial · Only evidence within its verified financial scope is authorized. The evidence retrieved so far is insufficient to fully confirm this requirement.

### Verified Findings · 已驗證財務事實

- Total net sales · 2025-09-27 · 416161000000 USD · [原表](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-78)
- Total net sales · 2024-09-28 · 391035000000 USD · [原表](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-79)
- Total net sales YoY · 2024-09-28 → 2025-09-27 · 6.425511782832738757400232716 % · [原表](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-79) [原表](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-78)

### Authorized Explanations · 已授權主張

- Management did not provide a confirmed explanation in the supplied evidence for the consolidated revenue increase from $391.035 billion in FY2024 to $416.161 billion in FY2025; the only authorized explanation available is regional and states that Americas net sales increased in 2025 compared to 2024 primarily due to higher net sales of iPhone and Services, partially offset by unfavorable foreign currency effects. · [0000320193-25-000079-t0023-r007](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) [0000320193-25-000079-p0287](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm)

### Structured Reconciliation · 結構化勾稽

本題無保存的勾稽結果。

### Review Observations · 人工覆核線索

- MINI R1 · supported · Provides consolidated revenue values for both periods.
- MINI R2 · partial · One passage gives a direct driver and offset for a net sales increase; another gives broader factors that may affect net sales, but not a full consolidated revenue explanation.

- 待覆核 · mini · [0000320193-25-000079-t0023-r007](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · 章節未記錄
  - 模型判定 · highly_relevant · direct · Contains comparable consolidated net sales values for both periods. 

> Total net sales | 2025-09-27: 416161000000 USD; start=2024-09-29; annual duration; citation=https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-78 | 2024-09-28: 391035000000 USD; start=2023-10-01; annual duration; citation=https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm#f-79


- 待覆核 · mini · [0000320193-25-000079-p0287](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · Item 7. MD&A → Segment Operating Performance
  - 模型判定 · highly_relevant · direct · Directly explains a regional net sales increase and offsetting foreign currency impact. Regional, not consolidated revenue.

> Americas net sales increased during 2025 compared to 2024 primarily due to higher net sales of iPhone and Services. The weakness in foreign currencies relative to the U.S. dollar had an unfavorable year-over-year impact on Americas net sales during 2025.


- 待覆核 · mini · [0000320193-25-000079-p0203](https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm) · Item 1A. Risk Factors → Financial Risks
  - 模型判定 · context · partial · General factors affecting net sales and margins, but not a specific year-over-year revenue change explanation. General factors only; no specific period change explanation.

> The Company’s net sales and gross margins are subject to volatility and downward pressure due to a variety of factors, including: continued industry-wide global product pricing pressures and product pricing actions that the Company may take in response to such pressures; increased competition; the Company’s ability to effectively stimulate demand for certain of its products and services; compressed product life cycles; supply shortages; potential increases in the cost of components, outside manufacturing services, and developing, acquiring and delivering content for the Company’s services; the Company’s ability to manage product quality and warranty costs effectively; shifts in the mix of products and services, or in the geographic, currency or channel mix, including to the extent that regulatory changes require the Company to modify its product and service offerings; fluctuations in foreign exchange rates; inflation and other macroeconomic pressures; the imposition of new or increased tariffs and other trade restrictions, their overall magnitude and duration, and retaliatory actions in response; and the introduction of new products or services, including new products or services with lower profit margins.


### Limitations & Follow-up · 缺口與後續查核

- R2 · evidence_insufficient · Only evidence within its verified financial scope is authorized. The evidence retrieved so far is insufficient to fully confirm this requirement.
  - 後續核對同期間及同口徑原文 · Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.
- 後續查核 · The supplied evidence is insufficient to verify management's explanation for the consolidated revenue change; the available disclosure is limited to Americas net sales and cannot be extended to consolidated revenue.
