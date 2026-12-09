# 輕量 Scope Review｜人工核准表

以下是待核准的預期，不是模型輸出或已核准 Golden。原文為保存的候選，章節路徑仍需人工查核；會計口徑與期間另行判斷。

## CAT-OCF

**查核目標：** How did management explain the change in operating cash flow during the period?（目標財務範圍：consolidated）

**0000018230-26-000008-live-p0342**

> Net cash provided by operating activities was $12.278 billion in 2025, compared with $11.437 billion in 2024. The increase was primarily due to lower working capital requirements and lower cash taxes paid. These were partially offset by lower profit before taxes, adjusted for non-cash items. Within working capital, changes in customer advances, accounts payable, and accrued wages, salaries, and employee benefits favorably impacted cash flow, partially offset by changes in inventories and receivables.

- 預期：`mismatch`；MP&E 定義排除 Financial Products，不能直接支持合併 OCF。
- 章節：Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Machinery, Power & Energy（沿用保存資料，待人工核對）
- 來源：https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm

**0000018230-26-000008-live-p0323**

> Consolidated operating cash flow for 2025 was $11.739 billion, down $296 million compared to 2024. The decrease was primarily due to lower profit before taxes, adjusted for non-cash items, partially offset by lower cash taxes paid and changes in accrued wages, salaries, and employee benefits.

- 預期：`aligned`；明示合併 OCF；仍須通過其他證據檢查。
- 章節：Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Sources of funds（沿用保存資料，待人工核對）
- 來源：https://www.sec.gov/Archives/edgar/data/18230/000001823026000008/cat-20251231.htm

## SBUX-INV

**查核目標：** How did management explain the change in inventory balances during the period?（目標財務範圍：consolidated）

**0000829224-25-000114-p0487**

> Cash provided by operating activities was $4.7 billion for fiscal 2025, compared to $6.1 billion for fiscal 2024. The change was primarily due to the decrease in net earnings of $1.9 billion and a net increase of $451.2 million in inventories, which was primarily driven by green and roasted coffee, largely due to elevated coffee prices. These impacts were partially offset by a net increase of $713.2 million in loss on disposal, impairment, and accelerated amortization of assets primarily driven by restructuring costs as part of the “Back to Starbucks” strategy and a net increase in accounts payable, primarily due to payment timing.

- 預期：`unknown`；這裡主要是會計衡量基礎不符；不能僅由 OCF 存貨調整證明期末存貨原因，財務範圍本身未充分確認。
- 章節：Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY, AND CAPITAL RESOURCES → Cash Flows（parser_observed_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm

## KO-CA

**查核目標：** How did management explain the change in current assets during the period?（目標財務範圍：consolidated）

**0001628280-26-010047-live-p0946**

> 1The increase in prepaid expenses and other current assets and other noncurrent assets in 2024 was primarily due to the IRS Tax Litigation Deposit. Refer to Note 12.

- 預期：`unknown`；2024 的流動與非流動科目說明，需由期間與會計口徑檢查排除；不要把期間問題直接當成財務範圍錯配。
- 章節：ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA → NOTE 21: NET CHANGE IN OPERATING ASSETS AND LIABILITIES（沿用保存資料，待人工核對）
- 來源：https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm

## AAPL-REV-PARTIAL

**查核目標：** Identify management disclosures that explain the consolidated revenue change, including material drivers and offsets.（目標財務範圍：consolidated）

**0000320193-25-000079-p0287**

> Americas net sales increased during 2025 compared to 2024 primarily due to higher net sales of iPhone and Services. The weakness in foreign currencies relative to the U.S. dollar had an unfavorable year-over-year impact on Americas net sales during 2025.

- 預期：`partial`；明示僅 Americas 營收；僅可保留局部說明，不可擴張為合併營收完整原因。
- 章節：Item 7. MD&A → Segment Operating Performance（parser_observed_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm

## MSFT-REV

**查核目標：** Identify management disclosures explaining the FY2025 consolidated revenue change, including the relevant drivers.（目標財務範圍：consolidated）

**MSFT-be03b245809a**

> Revenue increased $36.6 billion or 15% with growth across each of our segments. Intelligent Cloud revenue increased driven by Azure. Productivity and Business Processes revenue increased driven by Microsoft 365 Commercial cloud. More Personal Computing revenue increased driven by Gaming and Search and news advertising.

- 預期：`aligned`；全公司營收增加及各部門成長並列，是否足夠支持指定主張仍須對照完整上下文。
- 章節：Item 7. MD&A → Fiscal Year 2025 Compared with Fiscal Year 2024（parser_observed_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm

**MSFT-11ff0d41f950**

> Microsoft 365 Commercial products and cloud services revenue increased $10.8 billion or 14%. Microsoft 365 Commercial cloud revenue grew 15% with Microsoft 365 Commercial seat growth of 6% driven by small and medium businesses and frontline worker offerings, as well as growth in revenue per user. Microsoft 365 Commercial products revenue grew 7% driven by the Windows Commercial on-premises components of Microsoft 365 suite sales and an increase in Office transactional purchasing with the launch of Office 2024.

- 預期：`partial`；僅 Microsoft 365 Commercial 的產品與雲端服務，不能自行推定為完整合併原因。
- 章節：Item 7. MD&A → Fiscal Year 2025 Compared with Fiscal Year 2024（parser_observed_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm

## MSFT-REV-segment-only

**查核目標：** Identify management disclosures explaining the FY2025 consolidated revenue change, including the relevant drivers.（目標財務範圍：consolidated）

**MSFT-11ff0d41f950**

> Microsoft 365 Commercial products and cloud services revenue increased $10.8 billion or 14%. Microsoft 365 Commercial cloud revenue grew 15% with Microsoft 365 Commercial seat growth of 6% driven by small and medium businesses and frontline worker offerings, as well as growth in revenue per user. Microsoft 365 Commercial products revenue grew 7% driven by the Windows Commercial on-premises components of Microsoft 365 suite sales and an increase in Office transactional purchasing with the launch of Office 2024.

- 預期：`partial`；僅 Microsoft 365 Commercial 的產品與雲端服務，保留局部支持及合併原因缺口。
- 章節：Item 7. MD&A → Fiscal Year 2025 Compared with Fiscal Year 2024（parser_observed_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm

## IBM-INFRA-REVENUE

**查核目標：** What explains the change in consolidated revenue in FY2025?（目標財務範圍：consolidated）

**IBM-2025-management-summary-infrastructure**

> Infrastructure revenue increased 12.1 percent as reported (10.4 percent adjusted for currency), reflecting strength in our new IBM z17.

- 預期：`unknown`；僅明示 Infrastructure 成長原因；此單句未直接交代其對合併營收變動的貢獻，不能直接擴大。若核對上下文有明示連結，再議 partial。
- 章節：Management Discussion → Financial Performance Summary（observed_external_source_human_review_required）
- 來源：https://www.sec.gov/Archives/edgar/data/51143/000005114326000010/ibm-20251231_d2.htm

## 核准事項

請逐項確認原文、章節、預期分類與理由；IBM 是否為未參與 Scope 開發的樣本也須確認。SBUX 與 KO 即使 Scope 為 unknown，仍分別須保留既有會計口徑及期間限制。
