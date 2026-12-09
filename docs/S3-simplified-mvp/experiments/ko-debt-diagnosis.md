# Q_DEBT_001｜Coca-Cola 離線診斷

2026-12-06。使用保存的 Coca-Cola 10-K 與 Company Facts，CIK 21344、accession 0001628280-26-010047，FY2024 與 FY2025。以下金額均為 USD 百萬。原表與 Company Facts 保存於 [一鍵驗收資料](../s3-question-coverage-integration/live/)。

| 合併資產負債表列 | iXBRL Concept（us-gaap） | FY2024 | FY2025 |
| --- | --- | ---: | ---: |
| Current maturities of long-term debt | LongTermDebtAndCapitalLeaseObligationsCurrent | 648（f-245） | 1,822（f-244） |
| Long-term debt（非流動） | LongTermDebtAndCapitalLeaseObligations | 42,375（f-253） | 42,119（f-252） |
| 含流動部分的帳面額，兩列加總 | Note 16 以 LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities 披露 | 43,023（f-2420） | 43,941（f-2418） |

四筆原表列的 context 為 c-33（2024-12-31）與 c-29（2025-12-31），皆為原公司、無維度的期末時點，unitref=usd（iso4217:USD），scale=6。兩期列名、Concept 與呈現口徑一致，並與 Note 11 的流動部分及非流動債務相符。Note 16 另列公允價值，本次採帳面額。租賃附註說明營業租賃負債列在應付及應計費用與其他非流動負債，可確認營業租賃不在此長債口徑。現有佐證未能獨立確認兩期長債是否包含融資租賃及其金額，不能從 Concept 名稱斷定包含或排除，也不能據此直接核可與既有純長債 Concept 等價。

## 現金流及調節

合併現金流量表的 ProceedsFromIssuanceOfDebt（FY2025 f-344、FY2024 f-345）為 4,980／12,061；RepaymentsOfDebtAndCapitalLeaseObligations（FY2025 f-347、FY2024 f-348）為支出 4,967／9,533。原表呈現為流出，iXBRL 償還值為正的金額。年度期間為 c-1 與 c-31，USD、scale=6。兩列包括短期工具，不能直接與上述長期債務帳面額勾稽。

MD&A 的 Financing Activities 分拆 FY2025 長債發行淨額 673（扣折價及發行成本）、長債償還 835；FY2024 對應披露為 8,752 與 2,988。FY2025 長債淨現金流為 -162，帳面額則增加 918。**43,023 + 673 − 835 = 42,861，距期末 43,941 尚有 +1,080 百萬美元待調節。** 欠缺相同範圍的完整帳面額變動證據。須核對匯兌、公允價值避險調整、折溢價或發行成本攤銷、非現金重分類及租賃口徑是否適用，再逐項量化。原表另有處分群組債務揭露（流動 f-664、非流動 f-668），目前無法據此認定其是差額的一部分或直接沖抵。

## 資料缺失、Registry 與實作建議

- 現有篩選映射為 LongTermDebtCurrent 和 LongTermDebtNoncurrent。保存 Company Facts 在同 accession、兩個日期下皆沒有符合的紀錄，匯入紀錄顯示 no_eligible_annual_fact。因此既有 Concept Discovery 缺少可供同值反查的起始 Fact，未產生待核可紀錄。上表是人工核對的候選；待會計口徑確認後，才適合用來源綁定的方式提出核可。
- **R1** 現行題庫只要求兩期含流動部分帳面額，尚無正式 R1 數值映射。兩期餘額與 +918 變動可以由原表核對後計算。若將發債與償還納入 R1 數值欄，來源須用以上 MD&A 的長債分拆。現行題庫將這兩項現金流列為 R2。
- **R2** 可引用 MD&A 的發行及償還分拆與 Note 11 的長債說明，並保留缺少完整變動原因的情況；不可把融資現金流彙總當成長債專屬現金流。
- **R3** 重播既有 Registry 離線測試通過。R3 有登記且為 not_evaluated／not_implemented。就本案財務診斷而言，差額仍 unresolved；建議將 +1,080 保留為待調節差額並附上輸入來源。若無法逐筆對應，維持 R3 缺口。

原始申報含 [資產負債表](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm#f-244)、[融資現金流](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm#f-344) 與 [帳面額附註](https://www.sec.gov/Archives/edgar/data/21344/000162828026010047/ko-20251231.htm#f-2418)。本輪僅離線診斷及紀錄，零 SEC、Embedding 或 LLM 呼叫。
