# 請你判斷：8 段需要確認的證據

日期：2026-12-28。先讀 [判斷標準](POLICY.zh-TW.md) 的第 1 節，再看這裡。**這份文件不含模型的答案、過去的授權結果和 Claude 的建議**；它們在 [分析](ANALYSIS.zh-TW.md)，請判斷完再看。

英文由程式從保存的財報逐字複製；中文大意由 Claude 翻譯。數字來自 SEC 資料，單位是百萬美元。

**怎麼回答**：每一段選 A、B、C 或 D。例如「1A 2B …」，有理由可以補一句。

| 類別 | 意思 |
|---|---|
| A | 直接說明這一題的指標為什麼變動，而且涵蓋整體變動 |
| B | 原因確實寫給這一題的指標，但只說明一部分 |
| C | 原因寫給相關指標、組成項目或某個部門 |
| D | 沒有充分的原因 |

## 案例 1｜Starbucks（2025 會計年度）

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：36,176.2 → 37,184.4 百萬美元（+1,008.2，+2.8%）
- **章節**：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024
- **段落**：p0279，[財報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

**完整原文**

> Total net revenues increased $1 billion, or 3%, over fiscal 2024, primarily due to higher revenues from company-operated stores ($979 million) and other revenues ($184 million), partially offset by a decline in revenues from licensed stores ($155 million).

**中文大意**：總營收增加 10 億美元（3%），主要因為直營店營收增加（9.79 億）和其他營收增加（1.84 億），部分被授權店營收減少（1.55 億）抵銷。

**前後文**

- p0280（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：直營店營收增加的原因（即案例 2）。

  > Company-operated store revenue increased $979 million, primarily driven by net new company-operated store growth of 5%, or 1,010 stores, over the past 12 months ($1.2 billion), prior to the 627 restructuring closures late in the fourth quarter of fiscal 2025, and incremental revenue from the conversion of 113 licensed stores to company-operated stores ($131 million) following the acquisition of 23.5 Degrees Topco Limited. Partially offsetting this increase was a 1% decline in comparable store sales ($408 million), attributable to a 2% decline in comparable transactions, partially offset by a 1% increase in average ticket, primarily due to annualization of prior year pricing.

- p0281（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：授權店營收減少的原因。

  > Licensed stores revenue decreased $155 million, primarily driven by lower product and equipment sales to, and royalty revenues from, our licensees in our North America segment ($143 million), the impact of the acquisition of 23.5 Degrees Topco Limited ($36 million), and by unfavorable foreign currency translation impacts ($22 million). These decreases were partially offset by higher product sales to, and royalty revenues from, our licensees in our International segment ($79 million).

- p0282（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：其他營收增加的原因。

  > Other revenues increased $184 million, primarily due to an increase in revenue in the Global Coffee Alliance ($99 million) and increased sales of cocoa butter to third parties ($66 million).

**你的判斷（案例 1）**：＿＿＿

## 案例 2｜Starbucks（2025 會計年度）

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：36,176.2 → 37,184.4 百萬美元（+1,008.2，+2.8%）
- **補充**：損益表把總營收分成三列：直營店、授權店、其他。
- **章節**：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024
- **段落**：p0280，[財報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

**完整原文**

> Company-operated store revenue increased $979 million, primarily driven by net new company-operated store growth of 5%, or 1,010 stores, over the past 12 months ($1.2 billion), prior to the 627 restructuring closures late in the fourth quarter of fiscal 2025, and incremental revenue from the conversion of 113 licensed stores to company-operated stores ($131 million) following the acquisition of 23.5 Degrees Topco Limited. Partially offsetting this increase was a 1% decline in comparable store sales ($408 million), attributable to a 2% decline in comparable transactions, partially offset by a 1% increase in average ticket, primarily due to annualization of prior year pricing.

**中文大意**：直營店營收增加 9.79 億美元，主要因為新開店（12 億）和授權店轉為直營（1.31 億），部分被同店銷售下降 1%（4.08 億）抵銷。

**前後文**

- p0279（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：總營收的變動（即案例 1）。

  > Total net revenues increased $1 billion, or 3%, over fiscal 2024, primarily due to higher revenues from company-operated stores ($979 million) and other revenues ($184 million), partially offset by a decline in revenues from licensed stores ($155 million).

**你的判斷（案例 2）**：＿＿＿

## 案例 3｜Starbucks（2025 會計年度）

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額）
- **數字**：5,408.8 → 2,936.6 百萬美元（−2,472.2，−45.7%）
- **章節**：Item 7. MD&A → Financial Highlights
- **段落**：p0273，[財報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922425000114/sbux-20250928.htm)

**完整原文**

> •Consolidated operating income decreased to $2.9 billion in fiscal 2025 compared to $5.4 billion in fiscal 2024. Fiscal 2025 operating margin was 7.9% compared to 15.0% in fiscal 2024. Operating margin contraction of 710 basis points was primarily due to restructuring costs associated with the closure of coffeehouses and simplification of our support organization (approximately 240 basis points), deleverage (approximately 210 basis points), investments in support of “Back to Starbucks,” which were largely in labor hours (approximately 130 basis points), and inflation (approximately 80 basis points).

**中文大意**：合併營業利益由 54 億降到 29 億美元。營業利益率由 15.0% 降到 7.9%。利益率下降 710 個基點，主要因為重組成本（約 240）、規模效益下降（約 210）、投資「Back to Starbucks」（約 130）和通膨（約 80）。

**前後文**

- p0272（Financial Highlights）：同一份清單的上一項：總營收。

  > •Total net revenues increased 3% to $37.2 billion in fiscal 2025 compared to $36.2 billion in fiscal 2024.

- p0274（Financial Highlights）：同一份清單的下一項：每股盈餘。

  > •Diluted earnings per share (“EPS”) for fiscal 2025 declined to $1.63, compared to EPS of $3.31 in fiscal 2024. The decrease was primarily driven by contraction in operating margin, including restructuring and impairment costs in support of our “Back to Starbucks” strategy, as compared to the prior year.

- p0288（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：重組和減損金額。

  > Restructuring and impairments were $892 million, largely due to costs associated with the closure of coffeehouses and simplification of our support organization. See Note 18, Restructuring, to the consolidated financial statements included in Item 8 of Part II of this 10-K, for further discussion.

- p0290（RESULTS OF OPERATIONS — FISCAL 2025 COMPARED TO FISCAL 2024）：結果討論的小結。

  > The combination of these changes resulted in an overall decrease in operating margin of 710 basis points in fiscal 2025 when compared to fiscal 2024.

**你的判斷（案例 3）**：＿＿＿

## 案例 4｜Devon Energy（2025 年）

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：全公司營業現金流
- **數字**：6,600 → 6,711 百萬美元（+111，+1.7%）
- **補充**：在這份財報的 MD&A 中，用關鍵字沒有找到其他說明本年營業現金流變動原因的段落。
- **章節**：Item 7. MD&A → Business and Industry Outlook
- **段落**：p0281，[財報原文](https://www.sec.gov/Archives/edgar/data/1090012/000119312526056485/dvn-20251231.htm)

**完整原文**

> In 2025, Devon marked its 54th anniversary in the oil and gas business and its 37th year as a public company. We generated $6.7 billion of operating cash flow in 2025, demonstrating resilience despite lower oil prices through higher production volumes and lower taxes. In April 2025, we announced our business optimization plan targeting $1.0 billion in annual pre-tax free cash flow improvements by the end of 2026 through enhanced capital efficiency, production optimization, commercial improvements and corporate cost reductions. We achieved approximately 85% of these improvements through 2025, with the remainder to be realized by year-end 2026.

**中文大意**：2025 年產生 67 億美元營業現金流，儘管油價較低，仍透過較高的產量和較低的稅負展現韌性。後面談的是 10 億美元的改善計畫。

**前後文**

- p0279（Executive Overview）：執行摘要：現金流受油氣價格影響。

  > Our net earnings and operating cash flow are highly dependent upon oil, gas and NGL prices, which can be volatile due to several varying factors. Commodity pricing remained stable through 2023 and 2024. During 2025, however, commodity prices have experienced heightened volatility and declines, driven primarily by economic uncertainty in global trade arising from geopolitical events and shifting trade policies, such as the imposition of tariffs by the U.S. and planned oil output increases by OPEC+. The graphs below show the trends in commodity prices over the past three years and their related impact on our net earnings, operating cash flow and capital investments.

- p0283（Business and Industry Outlook）：同一節稍後：油價和前一年比較。

  > In 2025, WTI oil prices averaged $64.87 per Bbl versus $75.79 per Bbl in 2024, an approximately 14% decline amid continued market volatility. Oil prices are expected to remain volatile in 2026 due to ongoing geopolitical supply risks, including developments in key producing regions, stronger forecasted non-OPEC production, and improving global demand. Henry Hub natural gas prices increased significantly in 2025, averaging $3.43 per Mcf compared to $2.27 per Mcf in 2024. Natural gas prices are expected to strengthen further in 2026 driven by increased LNG export capacity, strong power generation demand across multiple sectors, and continued producer discipline. Our 2026 cash flow is partly protected from commodity price volatility due to our current hedge position that covers approximately 30% of our anticipated oil and gas volumes. In order to further insulate our cash flow, we continue to examine and, when appropriate, execute attractive regional basis swap hedges to protect price realizations across our portfolio. With continued capital efficiency gains and operational improvements, we expect to generate material amounts of free cash flow at current commodity price levels.

**你的判斷（案例 4）**：＿＿＿

## 案例 5｜CF Industries（2025 年）

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（公司稱 operating earnings）
- **數字**：1,746 → 2,300 百萬美元（+554，+31.7%）
- **補充**：毛利：2,056 → 2,724 百萬美元。在 MD&A 中，用關鍵字沒有找到直接說明營業利益變動原因的段落。
- **章節**：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Financial Executive Summary
- **段落**：p0380，[財報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm)

**完整原文**

> Gross margin increased by $668 million, or 32%, to $2.72 billion for the year ended December 31, 2025 compared to $2.06 billion for the year ended December 31, 2024. The increase in gross margin was due primarily to a 19% increase in average selling prices to $372 per ton in 2025 from $313 per ton in 2024, which increased gross margin by $1.06 billion, partially offset by higher natural gas costs, including the impact of realized derivatives, which decreased gross margin by $316 million.

**中文大意**：毛利增加 6.68 億美元（32%），主要因為平均售價上漲 19%（+10.6 億），部分被較高的天然氣成本（−3.16 億）抵銷。

**前後文**

- p0379（CF INDUSTRIES HOLDINGS, INC. → Financial Executive Summary）：同一節的上一段：淨利的變動。

  > We reported net earnings attributable to common stockholders of $1.46 billion in 2025 compared to $1.22 billion in 2024, an increase in net earnings of $237 million, or 19%. The increase in net earnings attributable to common stockholders primarily reflects an increase in gross margin of $668 million partially offset by the following factors: (i) a higher income tax provision due to higher net earnings in 2025, (ii) higher net earnings attributable to noncontrolling interests, (iii) higher net interest expense, and (iv) asset impairment, as described under “Yazoo City Incident” and “Abandonment of Electrolyzer Project,” above.

**你的判斷（案例 5）**：＿＿＿

## 案例 6｜CF Industries（2025 年）

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（公司稱 operating earnings）
- **數字**：1,746 → 2,300 百萬美元（+554，+31.7%）
- **補充**：銷售及管理費用：320 → 364 百萬美元。
- **章節**：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.
- **段落**：p0418，[財報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm)

**完整原文**

> Selling, general and administrative expenses increased $44 million, or 14%, to $364 million in 2025 compared to $320 million in 2024. The increase reflects higher incentive compensation due primarily to strong operating performance and higher costs related to certain corporate initiatives, including our clean energy initiatives.

**中文大意**：銷售及管理費用增加 4,400 萬美元（14%），反映較高的獎酬和部分公司計畫的成本。

**前後文**

- p0417（CF INDUSTRIES HOLDINGS, INC.）：這項費用包含什麼。

  > Our selling, general and administrative expenses consist primarily of corporate office expenses such as salaries and other payroll-related costs for our executive, administrative, legal, financial, IT, and sales functions, as well as professional service fees, including those for corporate initiatives, amortization of definite-lived intangible assets, and certain taxes and insurance.

**你的判斷（案例 6）**：＿＿＿

## 案例 7｜CF Industries（2025 年）

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（公司稱 operating earnings）
- **數字**：1,746 → 2,300 百萬美元（+554，+31.7%）
- **補充**：其他營業淨額：10 → 25 百萬美元收入。
- **章節**：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.
- **段落**：p0423，[財報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440426000007/cf-20251231.htm)

**完整原文**

> Other operating—net was $25 million of income in 2025 compared to $10 million of income in 2024. Higher income in 2025 was due primarily to approximately $42 million of 45Q Tax Credits earned as a result of CO2 sequestered in the second half of 2025 and lower FEED study costs for our clean energy initiatives compared to 2024. These factors that increased income were partially offset by lower gains on sales of emission credits compared to 2024. See “Our Strategy,” above, for additional information related to our clean energy initiatives.

**中文大意**：「其他營業淨額」由 1,000 萬增加到 2,500 萬美元收入，主要因為約 4,200 萬美元的稅額抵減，部分被較少的排放額度出售利益抵銷。

**前後文**

- p0422（CF INDUSTRIES HOLDINGS, INC.）：這個項目包含什麼。

  > Other operating—net includes administrative costs that do not relate directly to our central operations and can include foreign currency transaction gains and losses, unrealized gains and losses on foreign currency derivatives, litigation expenses, gains and losses on the disposal of fixed assets, costs related to our clean energy initiatives, such as front-end engineering and design (FEED) study costs and development costs for our Blue Point joint venture, and 45Q Tax Credits.

**你的判斷（案例 7）**：＿＿＿

## 案例 8｜Union Pacific（2025 年）

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：全公司營業現金流
- **數字**：9,346 → 9,290 百萬美元（−56，−0.6%）
- **章節**：Item 7. MD&A → EXECUTIVE SUMMARY → 2025 Results
- **段落**：p0212，[財報原文](https://www.sec.gov/Archives/edgar/data/100885/000010088526000037/unp-20251231.htm)

**完整原文**

> We generated $9.3 billion of cash provided by operating activities, yielded free cash flow of $2.3 billion after reductions of $3.8 billion for cash used in investing activities and $3.2 billion in dividends paid. Cash provided by operating activities was positively impacted by $0.3 billion due to the enactment of H.R.1 and the reinstatement of 100% bonus depreciation.

**中文大意**：營業活動產生 93 億美元現金。H.R.1 法案生效和恢復 100% 紅利折舊，對營業現金流有 3 億美元的正面影響。

**前後文**

- p0265（LIQUIDITY AND CAPITAL RESOURCES → Operating activities）：流動性一節：現金流減少的原因。

  > Cash provided by operating activities decreased in 2025 compared to 2024 due to timing of payments to taxing authorities and purchased tax credits.

- p0266（LIQUIDITY AND CAPITAL RESOURCES → Operating activities）：流動性一節：H.R.1 法案的影響。

  > On July 4, 2025, H.R.1 was enacted that makes key elements of the 2017 Tax Cuts and Jobs Act permanent, including provisions for 100% bonus depreciation on qualified property and fully expensing internally developed software, which has and will continue to favorably impact our cash provided by operating activities.

**你的判斷（案例 8）**：＿＿＿
