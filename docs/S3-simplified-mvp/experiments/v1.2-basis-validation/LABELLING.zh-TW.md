# 請你標記：66 段證據（27 題）

日期：2026-12-28。這些標籤會成為付費驗證的標準答案，呼叫模型之前就凍結。

**這份文件不含模型的答案、過去的授權結果和 Claude 的建議。** 英文由程式從保存的年報逐字複製；大意由 Claude 整理，如果和原文不一致，以原文為準。數字來自 SEC 資料。

這些段落全部來自**前一年度**的年報，模型從來沒有看過，也沒有用來設計名稱規則或 Prompt。

## 怎麼回答

每一段選一個字母，回覆「1A 2C 3C …」就可以。不確定的段落寫「？」並補一句，我會把它留在「待確認」；全部決定之後才會凍結。

| 類別 | 意思 |
|---|---|
| A 直接完整 | 直接說明這一題的指標為什麼變動，而且涵蓋整體變動 |
| B 直接部分 | 原因確實寫給這一題的指標本身，但只說明一部分 |
| C 相關證據 | 相關指標、組成項目、部門、不同會計口徑，或同一指標但不同分析對象及比較基準的有效資訊 |
| D 證據不足 | 沒有充分的原因 |

三個提醒，都來自你已經決定的政策：

1. **同一段文字可能出現在兩題**，例如可口可樂的營業利益和營業利益率。請按各題的指標分別判斷。
2. **對本期的影響，不等於和前一年比較的變動原因。**標題和前後文可以補充比較期間，但不能補充財報沒有寫的因果關係。
3. 淨利題問的是**歸屬母公司股東**的淨利。

## 題目 1｜Coca-Cola（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：11,311 → 9,992（−1,319，−11.7%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/21344/000002134425000011/ko-20241231.htm)

### 第 1 段（p0451）

章節：Item 7. MD&A → OPERATIONS REVIEW → Gross Profit Margin

> Our gross profit margin increased to 61.1% in 2024 from 59.5% in 2023. This increase was primarily due to the impact of favorable pricing initiatives and the refranchising of our bottling operations in the Philippines, Bangladesh and certain territories in India, partially offset by the unfavorable impact of foreign currency exchange rate fluctuations and higher commodity costs.

**大意**：毛利率從 59.5% 升到 61.1%，主要因為漲價和裝瓶業務轉為特許經營，部分被匯率和原物料成本抵銷。

**你的判斷（1）**：＿＿＿

### 第 2 段（p0453）

章節：Item 7. MD&A → OPERATIONS REVIEW → Selling, General and Administrative Expenses

> Selling, general and administrative expenses increased $610 million, or 4%, in 2024. This increase was primarily due to higher advertising expenses, stock-based compensation expense and other operating expenses, partially offset by a decrease in selling and distribution expenses. The increase in other operating expenses was primarily due to increased charitable donations, higher employee costs, higher other marketing expenses and an asset impairment charge related to certain prototypes. The decrease in selling and distribution expenses was primarily due to the refranchising of our bottling operations in the Philippines, Bangladesh and certain territories in India, partially offset by increases in Costa expenses. In 2024, foreign currency exchange rate fluctuations decreased selling, general and administrative expenses by 4%. Refer to Note 17 of Notes to Consolidated Financial Statements for more information on the impairment charge.

**大意**：銷售及管理費用增加 6.10 億（4%），主要因為廣告、股份薪酬和其他營業費用增加，部分被銷售及配送費用減少抵銷。

**你的判斷（2）**：＿＿＿

### 第 3 段（p0463）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> Operating income was $9,992 million in 2024, compared to $11,311 million in 2023, a decrease of $1,319 million, or 12%. The decrease in operating income was primarily driven by higher commodity costs; higher selling, general and administrative expenses; higher other operating charges; the impact of refranchising our bottling operations in the Philippines, Bangladesh and certain territories in India; and an unfavorable foreign currency exchange rate impact of 11%. These items were partially offset by concentrate sales volume growth of 2% and favorable pricing initiatives.

**大意**：營業利益減少 13.19 億（12%），主要因為原物料成本、銷售及管理費用、其他營業支出增加，裝瓶業務轉為特許經營，以及匯率不利影響 11%；部分被濃縮液銷量成長和漲價抵銷。

**你的判斷（3）**：＿＿＿

### 第 4 段（p0464）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> The decrease in our operating margin on a consolidated basis was primarily due to higher commodity costs; higher selling, general and administrative expenses; higher other operating charges; and an unfavorable foreign currency exchange rate impact. The impact of these items was partially offset by favorable pricing initiatives and the impact of refranchising our bottling operations in the Philippines, Bangladesh and certain territories in India.

**大意**：合併營業利益率下降，主要因為原物料成本、銷售及管理費用、其他營業支出增加和匯率不利；部分被漲價和裝瓶業務轉為特許經營抵銷。

**你的判斷（4）**：＿＿＿

### 第 5 段（p0465）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> In 2024, fluctuations in foreign currency exchange rates unfavorably impacted consolidated operating income by 11% due to a stronger U.S. dollar compared to certain foreign currencies, including the Argentine peso, Mexican peso, Brazilian real, Zimbabwean dollar, Turkish lira, Nigerian naira and Japanese yen, which had an unfavorable impact on our Latin America; Europe, Middle East and Africa; and Asia Pacific operating segments. The unfavorable impact of a stronger U.S. dollar compared to the currencies listed above was partially offset by the impact of a weaker U.S. dollar compared to certain other foreign currencies, including the euro and British pound, which had a favorable impact on our Europe, Middle East and Africa and Global Ventures operating segments. Refer to the heading “Liquidity, Capital Resources and Financial Position — Foreign Exchange” below.

**大意**：2024 年匯率波動使合併營業利益受到 11% 的不利影響，原因是美元對多種貨幣升值；部分被美元對歐元、英鎊貶值抵銷。

**你的判斷（5）**：＿＿＿

### 第 6 段（p0466）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> The Company’s Europe, Middle East and Africa operating segment reported operating income of $4,125 million and $4,202 million for the years ended December 31, 2024 and 2023, respectively. The decrease in operating income was primarily driven by a decline in concentrate sales volume of 1%, higher commodity costs, increased marketing spending, higher operating expenses and an unfavorable foreign currency exchange rate impact of 15%, partially offset by favorable pricing initiatives.

**大意**：歐洲、中東及非洲部門的營業利益是 41.25 億，前一年 42.02 億；減少的原因是銷量下降、成本和行銷費用增加、匯率不利，部分被漲價抵銷。

**你的判斷（6）**：＿＿＿

## 題目 2｜Coca-Cola（2024 會計年度）：營業利益率

- **問題**：管理階層如何說明營業利益率的變動？
- **目標指標**：全公司營業利益率（比率，不是金額）
- **數字**：24.7% → 21.2%（Python 計算：營業利益 ÷ 營收）
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/21344/000002134425000011/ko-20241231.htm)

### 第 7 段（p0463）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> Operating income was $9,992 million in 2024, compared to $11,311 million in 2023, a decrease of $1,319 million, or 12%. The decrease in operating income was primarily driven by higher commodity costs; higher selling, general and administrative expenses; higher other operating charges; the impact of refranchising our bottling operations in the Philippines, Bangladesh and certain territories in India; and an unfavorable foreign currency exchange rate impact of 11%. These items were partially offset by concentrate sales volume growth of 2% and favorable pricing initiatives.

**大意**：營業利益減少 13.19 億（12%），主要因為原物料成本、銷售及管理費用、其他營業支出增加，裝瓶業務轉為特許經營，以及匯率不利影響 11%；部分被濃縮液銷量成長和漲價抵銷。

**你的判斷（7）**：＿＿＿

### 第 8 段（p0464）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> The decrease in our operating margin on a consolidated basis was primarily due to higher commodity costs; higher selling, general and administrative expenses; higher other operating charges; and an unfavorable foreign currency exchange rate impact. The impact of these items was partially offset by favorable pricing initiatives and the impact of refranchising our bottling operations in the Philippines, Bangladesh and certain territories in India.

**大意**：合併營業利益率下降，主要因為原物料成本、銷售及管理費用、其他營業支出增加和匯率不利；部分被漲價和裝瓶業務轉為特許經營抵銷。

**你的判斷（8）**：＿＿＿

### 第 9 段（p0465）

章節：Item 7. MD&A → OPERATIONS REVIEW → Operating Income and Operating Margin

> In 2024, fluctuations in foreign currency exchange rates unfavorably impacted consolidated operating income by 11% due to a stronger U.S. dollar compared to certain foreign currencies, including the Argentine peso, Mexican peso, Brazilian real, Zimbabwean dollar, Turkish lira, Nigerian naira and Japanese yen, which had an unfavorable impact on our Latin America; Europe, Middle East and Africa; and Asia Pacific operating segments. The unfavorable impact of a stronger U.S. dollar compared to the currencies listed above was partially offset by the impact of a weaker U.S. dollar compared to certain other foreign currencies, including the euro and British pound, which had a favorable impact on our Europe, Middle East and Africa and Global Ventures operating segments. Refer to the heading “Liquidity, Capital Resources and Financial Position — Foreign Exchange” below.

**大意**：2024 年匯率波動使合併營業利益受到 11% 的不利影響，原因是美元對多種貨幣升值；部分被美元對歐元、英鎊貶值抵銷。

**你的判斷（9）**：＿＿＿

## 題目 3｜Coca-Cola（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：11,599 → 6,805（−4,794，−41.3%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/21344/000002134425000011/ko-20241231.htm)

### 第 10 段（p0498）

章節：Item 7. MD&A → LIQUIDITY, CAPITAL RESOURCES AND FINANCIAL POSITION → Cash Flows from Operating Activities

> Net cash provided by operating activities for the years ended December 31, 2024 and 2023 was $6,805 million and $11,599 million, respectively, a decrease of $4,794 million, or 41%. This decrease was primarily driven by the $6.0 billion IRS Tax Litigation Deposit, an unfavorable impact due to foreign currency exchange rate fluctuations, higher other tax payments, increased charitable donations, and the reduced operating cash flows resulting from the refranchising of our bottling operations. The decrease was also impacted by additional annual incentive payments in the current year due to improved business performance in the prior year. These items were partially offset by strong cash operating results, the transfer of surplus international plan assets from pension trusts to general assets of the Company, payments in the prior year resulting from the buildup of inventory to manage potential supply chain disruptions, increased dividend payments from our equity method investees, and $167 million of the $275 million milestone payment for fairlife in the prior year. Refer to Note 2 of Notes to Consolidated Financial Statements for additional information on the refranchising of our bottling operations. Refer to Note 12 of Notes to Consolidated Financial Statements for additional information on the tax litigation. Refer to Note 14 of Notes to Consolidated Financial Statements for additional information on the pension transfer. Refer to Note 17 of Notes to Consolidated Financial Statements for additional information on the milestone payment for fairlife.

**大意**：營業現金流減少 47.94 億（41%），主要因為 60 億的國稅局訴訟保證金、匯率、其他稅款、捐款和裝瓶業務轉為特許經營；部分被營運現金表現等項目抵銷。

**你的判斷（10）**：＿＿＿

## 題目 4｜CF Industries（2024 會計年度）：淨利

- **問題**：管理階層如何說明淨利的變動？
- **目標指標**：歸屬母公司股東的淨利
- **數字**：歸屬母公司 1,525 → 1,218（−307，−20.1%）；含非控制權益 1,838 → 1,477，單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440425000006/cf-20241231.htm)

### 第 11 段（p0343）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Financial Executive Summary

> We reported net earnings attributable to common stockholders of $1.22 billion in 2024 compared to $1.53 billion in 2023, a decrease in net earnings of 20%, or $307 million. The decrease in net earnings primarily reflects a decrease in gross margin partially offset by a lower income tax provision and a decrease in net earnings attributable to the noncontrolling interest.

**大意**：歸屬普通股股東的淨利是 12.2 億，前一年 15.3 億，減少 3.07 億（20%）；主要反映毛利減少，部分被所得稅減少和歸屬非控制權益的淨利減少抵銷。

**你的判斷（11）**：＿＿＿

### 第 12 段（p0344）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Financial Executive Summary

> Gross margin decreased by $489 million, or 19%, to $2.06 billion for the year ended December 31, 2024 compared to $2.55 billion for the year ended December 31, 2023. The decrease in gross margin was due primarily to a 10% decrease in average selling prices to $313 per ton in 2024 from $347 per ton in 2023, which decreased gross margin by $716 million, excluding the impact of the Waggaman acquisition, and a decrease in sales volume, which decreased gross margin by $123 million, excluding the impact of the Waggaman acquisition. These factors that decreased gross margin were partially offset by (i) lower natural gas costs, which increased gross margin by $436 million, excluding the impact of the Waggaman acquisition, and (ii) the impact of the Waggaman acquisition completed on December 1, 2023, which increased our 2024 gross margin by $57 million due to the incremental eleven months of ownership compared to 2023.

**大意**：毛利減少 4.89 億（19%），主要因為平均售價下降 10% 和銷量下降；部分被天然氣成本下降和收購 Waggaman 抵銷。

**你的判斷（12）**：＿＿＿

### 第 13 段（p0345）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Financial Executive Summary

> Lower gross margin was partially offset by a decrease in the income tax provision of $125 million due primarily to lower pre-tax earnings in 2024 and a decrease of $54 million in net earnings attributable to the noncontrolling interest.

**大意**：毛利減少，部分被所得稅減少 1.25 億和歸屬非控制權益的淨利減少 5,400 萬抵銷。

**你的判斷（13）**：＿＿＿

### 第 14 段（p0397）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Net earnings attributable to noncontrolling interest decreased $54 million, or 17%, to $259 million in 2024 compared to $313 million in 2023 due to lower earnings of CFN driven by lower average selling prices as described above under “Net Sales,” partially offset by lower natural gas costs.

**大意**：歸屬非控制權益的淨利減少 5,400 萬（17%），因為 CFN 的獲利下降，原因是平均售價下降，部分被天然氣成本下降抵銷。

**你的判斷（14）**：＿＿＿

### 第 15 段（p0399）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Net earnings per share attributable to common stockholders decreased 14% to $6.74 per diluted share in 2024 from $7.87 per diluted share in 2023. This decrease was due primarily to a decrease in gross margin, driven by lower average selling prices, partially offset by lower natural gas costs. Lower gross margin was partially offset by a decrease in the income tax provision resulting from lower profitability and a decrease in net earnings attributable to the noncontrolling interest. Additionally, diluted weighted-average common shares outstanding declined 7% from 193.8 million shares for 2023 to 180.7 million shares for 2024, due primarily to repurchases of common shares under our share repurchase programs.

**大意**：每股盈餘下降 14%，主要因為毛利減少，部分被所得稅和歸屬非控制權益的淨利減少抵銷；流通股數也因買回股票減少 7%。

**你的判斷（15）**：＿＿＿

## 題目 5｜CF Industries（2024 會計年度）：營收

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：6,631 → 5,936（−695，−10.5%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440425000006/cf-20241231.htm)

### 第 16 段（p0372）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Our total net sales decreased $695 million, or 10%, to $5.94 billion in 2024 compared to $6.63 billion in 2023. The change in our net sales reflects (i) the impact of the Waggaman acquisition completed on December 1, 2023, which increased our net sales by $249 million, and (ii) a $944 million, or 14%, decline in our net sales excluding the impact of the Waggaman acquisition, due to a 10% decrease in average selling prices and a 4% decrease in sales volume.

**大意**：總營收減少 6.95 億（10%）：收購 Waggaman 增加 2.49 億；其餘減少 9.44 億，因為平均售價下降 10%、銷量下降 4%。

**你的判斷（16）**：＿＿＿

### 第 17 段（p0373）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Our average selling price was $313 per ton in 2024 compared to $347 per ton in 2023, a decrease of 10%, due to lower average selling prices across all of our segments, as lower global energy costs reduced the global market clearing price required to meet global demand. The impact of lower average selling prices, excluding the impact of the Waggaman acquisition, was a decrease in net sales of approximately $716 million for 2024 compared to 2023.

**大意**：平均售價每噸 313 美元，下降 10%，因為全球能源成本下降。售價下降使營收減少約 7.16 億（不含 Waggaman）。

**你的判斷（17）**：＿＿＿

### 第 18 段（p0374）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Our total sales volume of 18.9 million product tons in 2024 was 1% lower compared to 19.1 million product tons in 2023, due primarily to lower sales volume in our UAN, AN and Other segments, partially offset by higher sales volume in our Ammonia segment driven by the impact of the Waggaman acquisition, which increased our 2024 sales volume by 644,000 tons due to the incremental eleven months of ownership compared to 2023. Excluding the impact of the Waggaman acquisition, the impact of lower sales volume was a decrease in net sales of approximately $228 million.

**大意**：總銷量下降 1%，主要因為 UAN、AN 和其他部門銷量下降，部分被氨部門增加抵銷。銷量下降使營收減少約 2.28 億（不含 Waggaman）。

**你的判斷（18）**：＿＿＿

### 第 19 段（p0408）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC. → Ammonia Segment

> Net Sales. Net sales in our Ammonia segment increased by $57 million, or 3%, to $1.74 billion in 2024 from $1.68 billion in 2023. The increase in our net sales reflects a 15% increase in sales volume, including the impact of the Waggaman acquisition completed on December 1, 2023, partially offset by a 10% decrease in average selling prices. Average selling prices decreased to $425 per ton in 2024 compared to $473 per ton in 2023 as lower global energy costs reduced the global market clearing price required to meet global demand.

**大意**：氨部門營收增加 5,700 萬（3%），因為銷量增加 15%，部分被平均售價下降 10% 抵銷。

**你的判斷（19）**：＿＿＿

## 題目 6｜CF Industries（2024 會計年度）：利息費用

- **問題**：管理階層如何說明利息費用的變動？
- **目標指標**：利息費用（總額，不是扣除利息收入或資本化利息後的淨額）
- **數字**：150 → 121（−29，−19.3%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1324404/000132440425000006/cf-20241231.htm)

### 第 20 段（p0390）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Interest expense was $121 million in 2024 compared to $150 million in 2023. The decrease of $29 million was due primarily to a reduction in interest on tax liabilities driven by a $36 million reduction in interest expense recognized in 2024 related to discretionary interest relief granted to us by Canadian taxing authorities that is further described above under “Items Affecting Comparability of Results—Canada Revenue Agency Competent Authority Matter.”

**大意**：利息費用是 1.21 億，前一年 1.50 億；減少 2,900 萬，主要因為加拿大稅務機關給予利息減免 3,600 萬。

**你的判斷（20）**：＿＿＿

### 第 21 段（p0392）

章節：Item 7. MD&A → CF INDUSTRIES HOLDINGS, INC.

> Interest income was $123 million in 2024 compared to $158 million in 2023. The decrease of $35 million was due primarily to a $52 million decrease in interest income on short-term investments in 2024, partially offset by $3 million of interest income in 2024 related to discretionary interest relief that is further described above under “Items Affecting Comparability of Results—Canada Revenue Agency Competent Authority Matter.”

**大意**：利息收入是 1.23 億，前一年 1.58 億；減少 3,500 萬，主要因為短期投資的利息收入減少。

**你的判斷（21）**：＿＿＿

## 題目 7｜Mondelez（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：5,502 → 6,345（+843，+15.3%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1103982/000110398225000030/mdlz-20241231.htm)

### 第 22 段（p0341）

章節：Item 7. MD&A → 2024 compared with 2023

> Total selling, general and administrative expenses decreased $563 million from 2023, which was net of benefits from a number of factors noted in the table above, including in part, favorable contingent consideration adjustments related to the Clif Bar acquisition and lower acquisition integration costs, lapping prior-year divestiture-related costs, the elimination of costs from the developed market gum business divested in 2023, lower remeasurement loss of net monetary position, a favorable currency translation impact related to expenses and lapping prior-year impact from the European Commission legal matter, marginally offset by costs incurred for the ERP System Implementation program and higher implementation costs incurred for the Simplify to Grow program. Excluding these factors, selling, general and administrative expenses increased $215 million from 2023. The increase was driven primarily by higher advertising and consumer promotion costs and higher overhead costs in part due to increased investments in route to market capabilities.

**大意**：銷售及管理費用減少 5.63 億，並列出多項影響因素；排除這些因素後增加 2.15 億，主要因為廣告及促銷和間接費用增加。

**你的判斷（22）**：＿＿＿

### 第 23 段（p0342）

章節：Item 7. MD&A → 2024 compared with 2023

> Unfavorable currency-related items, net of the adjustment for extreme pricing in Argentina, decreased operating income by $191 million primarily due to the strength of the U.S. dollar relative to most currencies, including the Argentinean peso, Russian ruble, Brazilian real, Egyptian pound, Turkish lira, Chinese yuan and Nigerian naira, partially offset by the strength of a few currencies relative to the U.S. dollar, primarily the British pound sterling and Polish zloty.

**大意**：不利的匯率項目使營業利益減少 1.91 億，主要因為美元對多數貨幣升值。

**你的判斷（23）**：＿＿＿

### 第 24 段（p0343）

章節：Item 7. MD&A → 2024 compared with 2023

> Operating income margin increased from 15.3% in 2023 to 17.4% in 2024. The increase in operating income margin was driven primarily by favorable year-over-year change in acquisition integration costs and contingent consideration adjustments, favorable year-over-year change in mark-to-market gains/(losses) from commodity and currency hedging activities, higher Adjusted Operating Income margin, lower divestiture-related costs, lapping prior-year impact from the European Commission legal matter and lower remeasurement loss of net monetary position, partially offset by higher intangible asset impairment charges, lapping the prior-year gain and the impact from the developed market gum business divested in 2023 and costs incurred for the ERP System Implementation program. Adjusted Operating Income margin increased from 15.9% in 2023 to 16.2% in 2024. The increase was driven primarily by higher net pricing, lower manufacturing costs driven by productivity and overhead cost leverage, partially offset by higher raw material costs and higher advertising and consumer promotion costs.

**大意**：營業利益率從 15.3% 升到 17.4%，主要因為收購整合成本、避險損益等項目的有利變動；部分被無形資產減損等項目抵銷。調整後的營業利益率另外說明。

**你的判斷（24）**：＿＿＿

### 第 25 段（p0389）

章節：Item 7. MD&A → 2024 compared with 2023

> Segment operating income increased $3 million (0.6%), primarily due to higher net pricing, lower remeasurement loss on net monetary position, lower manufacturing costs driven by productivity, lower acquisition integration costs and lower other selling, general and administrative expenses. These favorable items were mostly offset by higher raw material costs, unfavorable currency-related items, unfavorable volume/mix, higher advertising and consumer promotion costs, higher costs incurred for the Simplify to Grow Program, costs incurred for the ERP Systems Implementation program and intangible asset impairment charges incurred in 2024.

**大意**：部門營業利益增加 300 萬（0.6%），主要因為淨價格上漲、製造成本下降等；大部分被原物料成本、匯率、銷量組合等項目抵銷。

**你的判斷（25）**：＿＿＿

## 題目 8｜Mondelez（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：4,714 → 4,910（+196，+4.2%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1103982/000110398225000030/mdlz-20241231.htm)

### 第 26 段（p0411）

章節：Item 7. MD&A → AMEA → Liquidity and Capital Resources

> The increase in net cash provided by operating activities in 2024 was primarily due to an increase in cash-basis net earnings, largely due to operating gains, partially offset by unfavorable year-over-year working capital movements, including the payment of the European Commission matter. Refer to Note 14, Commitments and Contingencies for additional information.

**大意**：2024 年營業現金流增加，主要因為現金基礎的淨利增加，部分被營運資金變動抵銷，包括支付歐盟委員會案件款項。

**你的判斷（26）**：＿＿＿

## 題目 9｜Northrop Grumman（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：2,537 → 4,370（+1,833，+72.3%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1133421/000113342125000006/noc-20241231.htm)

### 第 27 段（p0322）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION → Operating Income and Margin Rate

> 2024 operating income increased $1.8 billion, or 72 percent, primarily due to higher operating income at Aeronautics Systems, largely driven by the prior year $1.56 billion charge on the B-21 program, as well as higher operating income at Space Systems and Defense Systems. 2024 operating income also increased due to a $122 million increase in the FAS/CAS operating adjustment, partially offset by $73 million of higher unallocated corporate expense, largely due to a $127 million increase in deferred state taxes related to the MTM benefit (expense) and prior year B-21 charge and $25 million of lower intangible amortization and PP&E step-up depreciation. 2024 operating margin rate increased to 10.6 percent from 6.5 percent reflecting the items above.

**大意**：營業利益增加 18 億（72%），主要因為航空系統部門前一年有 15.6 億的 B-21 損失，以及太空和國防系統部門增加；另有退休金調整和總部費用的影響。營業利益率升到 10.6%，反映上述項目。

**你的判斷（27）**：＿＿＿

### 第 28 段（p0343）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION

> 2024 segment operating income increased $1.8 billion, or 65 percent, primarily due to higher operating income at Aeronautics Systems, largely driven by the prior year $1.56 billion charge on the B-21 program, as well as higher operating income at Space Systems and Defense Systems. Segment operating margin rate increased to 11.1 percent reflecting higher operating margin rates at Aeronautics Systems and Space Systems, partially offset by a lower operating margin rate at Mission Systems.

**大意**：各部門營業利益合計增加 18 億（65%），主要因為航空系統部門前一年的 B-21 損失，以及太空和國防系統部門增加。部門利益率升到 11.1%。

**你的判斷（28）**：＿＿＿

### 第 29 段（p0347）

章節：Item 7. MD&A → AERONAUTICS SYSTEMS → Operating Income

> 2024 operating income increased $1.7 billion primarily due to the prior year $1.56 billion charge on the B-21 program as well as higher sales. Operating margin rate increased to 9.8 percent principally due to the prior year B-21 charge.

**大意**：營業利益增加 17 億，主要因為前一年的 15.6 億 B-21 損失和營收增加。（這一節是航空系統部門）

**你的判斷（29）**：＿＿＿

## 題目 10｜Northrop Grumman（2024 會計年度）：淨利

- **問題**：管理階層如何說明淨利的變動？
- **目標指標**：歸屬母公司股東的淨利
- **數字**：2,056 → 4,174（+2,118，+103.0%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1133421/000113342125000006/noc-20241231.htm)

### 第 30 段（p0331）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION → Net Earnings

> 2024 net earnings increased $2.1 billion, or 103 percent, primarily due to $1.8 billion of higher operating income, an $865 million increase in our MTM benefit (expense), and a $126 million increase in the non-operating FAS pension benefit. These increases were partially offset by a $552 million increase in income tax expense, a $97 million gain

**大意**：淨利增加 21 億（103%），主要因為營業利益增加 18 億、退休金按市價評價利益增加 8.65 億等；部分被所得稅增加 5.52 億等項目抵銷。

**前後文**：原文在這裡跨頁，程式保存的這一段到此為止。下一段接著寫：

  > recognized in the prior year upon the sale of our minority investment in an Australian business, and $76 million of higher interest expense on our long-term debt.

**你的判斷（30）**：＿＿＿

### 第 31 段（p0336）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION → Diluted Earnings Per Share

> 2024 diluted earnings per share increased $14.81, or 109 percent, reflecting the 103 percent increase in net earnings described above and a 3 percent reduction in weighted-average diluted shares outstanding.

**大意**：稀釋每股盈餘增加 14.81 美元（109%），反映淨利增加 103% 和流通股數減少 3%。

**你的判斷（31）**：＿＿＿

## 題目 11｜Northrop Grumman（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：3,875 → 4,388（+513，+13.2%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1133421/000113342125000006/noc-20241231.htm)

### 第 32 段（p0381）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION → Operating Cash Flow

> 2024 cash provided by operating activities increased $513 million, or 13 percent, principally due to improved trade working capital, largely driven by lower net tax payments, as well as higher net earnings.

**大意**：營業現金流增加 5.13 億（13%），主要因為營運資金改善（主要來自淨稅款減少），以及淨利增加。

**你的判斷（32）**：＿＿＿

### 第 33 段（p0385）

章節：Item 7. MD&A → NORTHROP GRUMMAN CORPORATION

> 2024 adjusted free cash flow increased $521 million, or 25 percent, principally due to higher net cash provided by operating activities.

**大意**：調整後自由現金流增加 5.21 億（25%），主要因為營業現金流增加。

**你的判斷（33）**：＿＿＿

## 題目 12｜Oracle（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：17,165 → 18,673（+1,508，+8.8%），單位百萬美元
- **期間**：2024-05-31 結束的年度，和 2023-05-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1341439/000095017024075605/orcl-20240531.htm)

### 第 34 段（p0422）

章節：Item 7. MD&A → Liquidity and Capital Resources

> Working capital: The decrease in working capital as of May 31, 2024 in comparison to May 31, 2023 was primarily due to $10.0 billion of long-term senior notes that were reclassified to current liabilities, cash used to pay dividends to our stockholders, cash used for capital expenditures, cash used for purchases of non-marketable investments, net cash used for our employee stock programs and cash used for repurchases of our common stock during fiscal 2024. These unfavorable impacts were partially offset by favorable impacts to our net current assets resulting from net income during fiscal 2024. Our working capital may be impacted by some or all of the aforementioned factors in future periods, the amounts and timing of which are variable.

**大意**：營運資金在 2024 年 5 月底比前一年減少，主要因為 100 億長期票據轉列流動負債、股利、資本支出等；部分被淨利抵銷。

**你的判斷（34）**：＿＿＿

### 第 35 段（p0425）

章節：Item 7. MD&A → Liquidity and Capital Resources

> Net cash provided by operating activities increased in fiscal 2024 relative to fiscal 2023 primarily due to higher net income, partially offset by certain cash unfavorable working capital changes, net.

**大意**：營業現金流增加，主要因為淨利增加，部分被營運資金的不利變動抵銷。

**你的判斷（35）**：＿＿＿

## 題目 13｜PepsiCo（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：11,986 → 12,887（+901，+7.5%），單位百萬美元
- **期間**：2024-12-28 結束的年度，和 2023-12-30 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/77476/000007747625000007/pep-20241228.htm)

### 第 36 段（p0285）

章節：OUR FINANCIAL RESULTS → Results of Operations – Consolidated Review → Consolidated Net Revenue and Operating Profit

> Operating profit increased 8% and operating margin improved 0.9 percentage points. Operating profit growth was primarily driven by effective net pricing, productivity savings and an 18-percentage-point impact of prior-year impairment charges related to the SodaStream business. These impacts were partially offset by certain operating cost increases, a decline in organic volume, an 8-percentage-point impact of higher impairment and other charges associated with our TBG investment and Juice Transaction-related receivables, a 5-percentage-point impact of higher restructuring charges and a 4-percentage-point unfavorable impact of an indirect tax reserve. Corporate unallocated expenses reflect a 3-percentage-point favorable impact driven primarily by a decrease in corporate expenses and prior-year contributions to The PepsiCo Foundation, Inc.

**大意**：營業利益成長 8%，營業利益率上升 0.9 個百分點。營業利益成長主要因為淨價格、生產力節省和前一年 SodaStream 減損；部分被成本增加、銷量下降等抵銷。

**你的判斷（36）**：＿＿＿

### 第 37 段（p0305）

章節：OUR FINANCIAL RESULTS → Results of Operations – Division Review → QFNA

> Operating profit decreased 38%, primarily reflecting the decrease in organic volume, certain operating cost increases and a 14-percentage-point impact of charges associated with the Quaker Recall, partially offset by productivity savings, a 12-percentage-point favorable impact of an insurance recovery related to the Quaker Recall, lower advertising and marketing expenses and effective net pricing.

**大意**：營業利益下降 38%，主要反映銷量下降、成本增加和桂格召回費用；部分被生產力節省、保險理賠等抵銷。（這一節是桂格北美部門）

**你的判斷（37）**：＿＿＿

### 第 38 段（p0316）

章節：OUR FINANCIAL RESULTS → Results of Operations – Division Review → Europe

> Operating profit increased 163%, primarily reflecting a 148-percentage-point favorable impact of the prior-year impairment charges related to the SodaStream business, the net revenue growth, productivity savings and a 17-percentage-point favorable impact of lower restructuring charges. These impacts were partially offset by certain operating cost increases, a 23-percentage-point impact of impairment and other charges associated with our TBG investment and Juice Transaction-related receivables, an 8-percentage-point impact of higher commodity costs and higher advertising and marketing costs.

**大意**：營業利益增加 163%，主要反映前一年 SodaStream 減損、營收成長等；部分被成本增加等抵銷。（這一節是歐洲部門）

**你的判斷（38）**：＿＿＿

## 題目 14｜PepsiCo（2024 會計年度）：利息費用

- **問題**：管理階層如何說明利息費用的變動？
- **目標指標**：利息費用（總額，不是扣除利息收入或資本化利息後的淨額）
- **數字**：819 → 919（+100，+12.2%），單位百萬美元
- **期間**：2024-12-28 結束的年度，和 2023-12-30 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/77476/000007747625000007/pep-20241228.htm)

### 第 39 段（p0287）

章節：OUR FINANCIAL RESULTS → Results of Operations – Consolidated Review → Other Consolidated Results

> Net interest expense and other increased $100 million, primarily due to higher interest rates on debt and higher average debt balances, partially offset by higher average cash balances and higher interest rates on average cash balances.

**大意**：「淨利息費用及其他」增加 1 億，主要因為債務利率和平均債務餘額上升；部分被平均現金餘額和現金利率上升抵銷。

**你的判斷（39）**：＿＿＿

## 題目 15｜Starbucks（2024 會計年度）：營收

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：35,975.6 → 36,176.2（+200.6，+0.6%），單位百萬美元
- **期間**：2024-09-29 結束的年度，和 2023-10-01 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922424000057/sbux-20240929.htm)

### 第 40 段（p0343）

章節：Item 7. MD&A → Overview

> Starbucks results for fiscal 2024 reflect a challenging operating environment, notably driven by reduced customer traffic compared to fiscal 2023, that pressured our financial results. Consolidated net revenues increased 1% to $36.2 billion in fiscal 2024 compared to $36.0 billion in fiscal 2023, primarily driven by incremental revenues from net new company-operated stores over the past 12 months, partially offset by a decrease in comparable store sales and the impact of unfavorable foreign currency translation.

**大意**：合併營收成長 1% 到 362 億，主要因為新開的直營店；部分被同店銷售下降和匯率抵銷。

**你的判斷（40）**：＿＿＿

### 第 41 段（p0356）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023

> Total net revenues increased $201 million, or 1%, over fiscal 2023, primarily due to higher revenues from company-operated stores ($304 million). The growth in company-operated store revenue was driven by incremental revenues from 1,426 net new company-operated stores, or a 7% increase, over the past 12 months ($1.2 billion). Partially offsetting this increase were a 2% decrease in comparable store sales ($629 million), attributable to a 4% decrease in comparable transactions, partially offset by a 2% increase in average ticket, primarily due to annualization of pricing, and unfavorable foreign currency translation impacts ($235 million).

**大意**：總營收增加 2.01 億（1%），主要因為直營店營收增加 3.04 億；直營店成長來自新開店，部分被同店銷售下降和匯率抵銷。

**你的判斷（41）**：＿＿＿

### 第 42 段（p0357）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023

> Licensed stores revenue decreased $8 million, primarily driven by lower product and equipment sales to, and royalty revenues from, our licensees in our International segment ($69 million) and unfavorable foreign currency translation impacts ($27 million), partially offset by higher product and equipment sales to, and royalty revenues from, our licensees in our North America segment ($80 million).

**大意**：授權店營收減少 800 萬，主要因為國際部門的設備銷售和權利金減少、匯率；部分被北美部門增加抵銷。

**你的判斷（42）**：＿＿＿

### 第 43 段（p0358）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023

> Other revenues decreased $95 million, primarily due to a decline in revenue in the Global Coffee Alliance ($125 million) following the sale of our Seattle’s Best Coffee brand to Nestlé in the second quarter of fiscal 2023 as well as product SKU optimization.

**大意**：其他營收減少 9,500 萬，主要因為出售 Seattle’s Best Coffee 品牌後，全球咖啡聯盟營收減少。

**你的判斷（43）**：＿＿＿

### 第 44 段（p0371）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023 → Segment Information

> International total net revenues for fiscal 2024 decreased $149 million, or 2%, primarily due to unfavorable foreign currency translation impacts ($252 million), as well as a 4% decline in comparable store sales ($210 million), driven by a 4% decline in average ticket. Also contributing to the decline in international total net revenues were lower product and equipment sales to, and royalty revenues from, our licensees ($69 million), largely driven by continued disruptions due to multiple international conflicts, partially offset by the performance of 654 net new licensed store openings over the past 12 months. These decreases were partially offset by net new company-operated store growth of 10%, or 893 stores, over the past 12 months ($378 million).

**大意**：國際部門營收減少 1.49 億（2%），主要因為匯率、同店銷售下降；部分被新開店抵銷。

**你的判斷（44）**：＿＿＿

## 題目 16｜Starbucks（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：5,870.8 → 5,408.8（−462.0，−7.9%），單位百萬美元
- **期間**：2024-09-29 結束的年度，和 2023-10-01 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922424000057/sbux-20240929.htm)

### 第 45 段（p0350）

章節：Item 7. MD&A → Financial Highlights

> •Consolidated operating income decreased to $5.4 billion in fiscal 2024 compared to $5.9 billion in fiscal 2023. Fiscal 2024 operating margin was 15.0% compared to 16.3% in fiscal 2023. Operating margin contraction of 130 basis points was primarily due to investments in store partner wages and benefits (approximately 140 basis points), deleverage (approximately 130 basis points), and increased promotional activity (approximately 100 basis points). These decreases were partially offset by pricing (approximately 180 basis points) and in-store operational efficiencies (approximately 130 basis points).

**大意**：合併營業利益降到 54 億，前一年 59 億。營業利益率是 15.0%，前一年 16.3%；下降 130 個基點，主要因為門市薪資、去槓桿和促銷，部分被漲價和營運效率抵銷。

**你的判斷（45）**：＿＿＿

### 第 46 段（p0351）

章節：Item 7. MD&A → Financial Highlights

> •Diluted earnings per share (“EPS”) for fiscal 2024 decreased to $3.31, compared to EPS of $3.58 in fiscal 2023. The decrease was primarily driven by contraction in operating margin as compared to the prior year.

**大意**：稀釋每股盈餘降到 3.31 美元，前一年 3.58；主要因為營業利益率下降。

**你的判斷（46）**：＿＿＿

### 第 47 段（p0370）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023 → Segment Information

> North America operating income for fiscal 2024 decreased 3% to $5.4 billion, compared to $5.5 billion in fiscal 2023. Operating margin contracted 90 basis points to 19.8%, primarily due to investments in store partner wages and benefits (approximately 150 basis points), deleverage (approximately 150 basis points), and increased promotional activity (approximately 100 basis points), partially offset by pricing (approximately 220 basis points) and in-store operational efficiencies (approximately 150 basis points).

**大意**：北美部門營業利益下降 3% 到 54 億。部門利益率下降 90 個基點，主要因為門市薪資、去槓桿和促銷；部分被漲價和營運效率抵銷。

**你的判斷（47）**：＿＿＿

## 題目 17｜Starbucks（2024 會計年度）：營業利益率

- **問題**：管理階層如何說明營業利益率的變動？
- **目標指標**：全公司營業利益率（比率，不是金額）
- **數字**：16.3% → 15.0%
- **期間**：2024-09-29 結束的年度，和 2023-10-01 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/829224/000082922424000057/sbux-20240929.htm)

### 第 48 段（p0350）

章節：Item 7. MD&A → Financial Highlights

> •Consolidated operating income decreased to $5.4 billion in fiscal 2024 compared to $5.9 billion in fiscal 2023. Fiscal 2024 operating margin was 15.0% compared to 16.3% in fiscal 2023. Operating margin contraction of 130 basis points was primarily due to investments in store partner wages and benefits (approximately 140 basis points), deleverage (approximately 130 basis points), and increased promotional activity (approximately 100 basis points). These decreases were partially offset by pricing (approximately 180 basis points) and in-store operational efficiencies (approximately 130 basis points).

**大意**：合併營業利益降到 54 億，前一年 59 億。營業利益率是 15.0%，前一年 16.3%；下降 130 個基點，主要因為門市薪資、去槓桿和促銷，部分被漲價和營運效率抵銷。

**你的判斷（48）**：＿＿＿

### 第 49 段（p0370）

章節：Item 7. MD&A → RESULTS OF OPERATIONS — FISCAL 2024 COMPARED TO FISCAL 2023 → Segment Information

> North America operating income for fiscal 2024 decreased 3% to $5.4 billion, compared to $5.5 billion in fiscal 2023. Operating margin contracted 90 basis points to 19.8%, primarily due to investments in store partner wages and benefits (approximately 150 basis points), deleverage (approximately 150 basis points), and increased promotional activity (approximately 100 basis points), partially offset by pricing (approximately 220 basis points) and in-store operational efficiencies (approximately 150 basis points).

**大意**：北美部門營業利益下降 3% 到 54 億。部門利益率下降 90 個基點，主要因為門市薪資、去槓桿和促銷；部分被漲價和營運效率抵銷。

**你的判斷（49）**：＿＿＿

## 題目 18｜Sherwin-Williams（2024 會計年度）：營收

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：23,051.9 → 23,098.5（+46.6，+0.2%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/89800/000008980025000030/shw-20241231.htm)

### 第 50 段（p0260）

章節：Item 7. MD&A → RESULTS OF OPERATIONS

> Consolidated Net sales for 2024 increased 0.2% primarily due to higher sales in the Paint Stores Group. This increase was partially offset by lower sales in the Consumer Brands and Performance Coatings Groups. Net sales of all consolidated foreign subsidiaries decreased to $4.426 billion in 2024 compared to $4.428 billion in 2023 primarily due to unfavorable currency translation impact in Latin America and lower Net sales in Asia as a result of the divestiture of the China architectural business, partially offset by higher Net sales in Europe as a result of acquisitions. Net sales of all operations other than consolidated foreign subsidiaries increased to $18.673 billion for 2024 compared to $18.624 billion for 2023.

**大意**：合併營收增加 0.2%，主要因為 Paint Stores 部門增加；部分被 Consumer Brands 和 Performance Coatings 部門減少抵銷。另列出海外子公司的營收。

**你的判斷（50）**：＿＿＿

### 第 51 段（p0262）

章節：Item 7. MD&A → RESULTS OF OPERATIONS

> Net sales in the Consumer Brands Group decreased 7.7% in 2024 primarily due to a low-single digit percentage sales volume decline primarily due to soft DIY demand in North America, 2.9% unfavorable foreign currency translation driven by Latin America and the impact from divestitures in the prior year. In 2024, the Consumer Brands Group opened 18 new stores and closed 2 locations for a net increase of 16 new stores. The total number of stores in operation at December 31, 2024 was 334 in Latin America.

**大意**：Consumer Brands 部門營收減少 7.7%，主要因為銷量下降、匯率不利和前一年的業務出售。

**你的判斷（51）**：＿＿＿

### 第 52 段（p0263）

章節：Item 7. MD&A → RESULTS OF OPERATIONS

> Net sales in the Performance Coatings Group decreased 0.7% in 2024 primarily due to selling price decreases, largely attributable to product mix, which impacted Net sales by a low-single digit percentage and unfavorable foreign currency translation. These decreases were partially offset by low-single digit volume growth, inclusive of the acquisition of SIC Holding GmbH in 2023 and the acquisition of a metal packaging coatings business in 2024. In 2024, the Performance Coatings Group added 2 net new branches, increasing the total to 324 branches.

**大意**：Performance Coatings 部門營收減少 0.7%，主要因為售價下降和匯率不利；部分被銷量成長（含收購）抵銷。

**你的判斷（52）**：＿＿＿

## 題目 19｜Sherwin-Williams（2024 會計年度）：利息費用

- **問題**：管理階層如何說明利息費用的變動？
- **目標指標**：利息費用（總額，不是扣除利息收入或資本化利息後的淨額）
- **數字**：417.5 → 415.7（−1.8，−0.4%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/89800/000008980025000030/shw-20241231.htm)

### 第 53 段（p0273）

章節：Item 7. MD&A → RESULTS OF OPERATIONS

> Interest expense decreased $1.8 million in 2024 compared to 2023 primarily due to a decrease in long-term debt, partially offset by higher interest expense as a result of an increase in short-term borrowings. See Note 7 to the consolidated financial statements in Item 8 for additional information on the Company’s outstanding debt.

**大意**：利息費用減少 180 萬，主要因為長期債務減少；部分被短期借款增加的利息抵銷。

**你的判斷（53）**：＿＿＿

## 題目 20｜Union Pacific（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：8,379 → 9,346（+967，+11.5%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/100885/000010088525000042/unp-20241231.htm)

### 第 54 段（p0173）

章節：Item 7. MD&A → EXECUTIVE SUMMARY → 2024 Results

> We generated $9.3 billion of cash provided by operating activities, yielded free cash flow of $2.8 billion after reductions of $3.3 billion for cash used in investing activities and $3.2 billion in dividends paid. Both cash provided by operating activities and free cash flow were higher by $384 million due to payments in 2023 related to back wages for agreements reached with our labor unions.

**大意**：營業現金流是 93 億。營業現金流和自由現金流都增加 3.84 億，因為 2023 年支付了工會協議的補發工資。

**你的判斷（54）**：＿＿＿

### 第 55 段（p0225）

章節：Item 7. MD&A → LIQUIDITY AND CAPITAL RESOURCES → Operating Activities

> Cash provided by operating activities increased in 2024 compared to 2023 due primarily to $384 million of payments in 2023 related to back wages for agreements reached with our labor unions and increased net income.

**大意**：2024 年營業現金流增加，主要因為 2023 年有 3.84 億的補發工資，以及淨利增加。

**你的判斷（55）**：＿＿＿

## 題目 21｜West Pharmaceutical（2024 會計年度）：營業利益

- **問題**：管理階層如何說明營業利益的變動？
- **目標指標**：全公司營業利益（金額，不是比率）
- **數字**：676.0 → 569.9（−106.1，−15.7%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/105770/000010577025000013/wst-20241231.htm)

### 第 56 段（p0230）

章節：Item 7. MD&A → RESULTS OF OPERATIONS → Operating Profit

> Proprietary Products – Proprietary Products operating profit decreased by $132.3 million, or 18.6%, in 2024, including an unfavorable foreign currency translation impact of $1.6 million, due to the factors described above, most notably lower gross profit driven by lower sales volume and an unfavorable mix of products sold.

**大意**：Proprietary Products 部門營業利益減少 1.323 億（18.6%），因為上述因素，最主要是銷量下降和產品組合不利使毛利減少。

**前後文**：同一節的前一段寫全公司的數字：

  > Consolidated operating profit decreased by $106.1 million, or 15.7%, in 2024, including an unfavorable foreign currency translation impact of $1.6 million, due to the factors described above.

**你的判斷（56）**：＿＿＿

### 第 57 段（p0231）

章節：Item 7. MD&A → RESULTS OF OPERATIONS → Operating Profit

> Contract-Manufactured Products – Contract-Manufactured Products operating profit increased by $0.2 million, or 0.3%, in 2024, due to the factors described above, most notably the increased sales prices.

**大意**：Contract-Manufactured Products 部門營業利益增加 20 萬（0.3%），因為上述因素，最主要是售價上漲。

**你的判斷（57）**：＿＿＿

## 題目 22｜West Pharmaceutical（2024 會計年度）：利息費用

- **問題**：管理階層如何說明利息費用的變動？
- **目標指標**：利息費用（總額，不是扣除利息收入或資本化利息後的淨額）
- **數字**：9.0 → 3.0（−6.0；財報這一列的名稱是「Interest expense, net」），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/105770/000010577025000013/wst-20241231.htm)

### 第 58 段（p0235）

章節：Item 7. MD&A → RESULTS OF OPERATIONS → Interest Expense, Net and Interest Income

> Interest expense, net, decreased by $6.0 million, or 66.7%, in 2024, primarily due to an increase in capitalized interest.

**大意**：「利息費用淨額」減少 600 萬（66.7%），主要因為資本化利息增加。

**你的判斷（58）**：＿＿＿

## 題目 23｜Royal Caribbean（2024 會計年度）：營收

- **問題**：管理階層如何說明營收的變動？
- **目標指標**：全公司總營收
- **數字**：13,900 → 16,484（+2,584，+18.6%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/884887/000088488725000050/rcl-20241231.htm)

### 第 59 段（p0407）

章節：Item 7. MD&A → Executive Overview

> Total revenues in 2024 were $16.5 billion compared to $13.9 billion in 2023 driven by strong ticket revenue and onboard revenue performance, inclusive of capacity growth. As a result of this, Gross Margin Yields increased 23.8% as-reported, and Net Yields increased 11.5% as-reported (11.6% in Constant-Currency), both compared to 2023. The strength in revenue and improved cash flow, combined with our margin expansion efforts allowed us to accelerate debt repayment, improving our debt maturity profile and strengthening our balance sheet.

**大意**：總營收 165 億，前一年 139 億，由船票和船上消費的強勁表現帶動，包含運力成長。另提到毛利收益率、淨收益率和償還債務。

**你的判斷（59）**：＿＿＿

### 第 60 段（p0412）

章節：Item 7. MD&A → Results of Operations

> •Total revenues increased by $2.6 billion for the year ended December 31, 2024 as compared to the same period in 2023. The increase was primarily due to an increase in capacity, ticket prices and onboard spending in 2024, compared to the same period in 2023.

**大意**：總營收增加 26 億，主要因為運力、票價和船上消費增加。

**你的判斷（60）**：＿＿＿

## 題目 24｜Royal Caribbean（2024 會計年度）：利息費用

- **問題**：管理階層如何說明利息費用的變動？
- **目標指標**：利息費用（總額，不是扣除利息收入或資本化利息後的淨額）
- **數字**：1,402 → 1,590（+188，+13.4%；財報這一列的名稱是「Interest expense, net of interest capitalized」），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/884887/000088488725000050/rcl-20241231.htm)

### 第 61 段（p0468）

章節：Item 7. MD&A → Year Ended December 31, 2024 Compared to Year Ended December 31, 2023

> Interest expense, net of interest capitalized for 2024 increased $188 million, to $(1.6) billion from $(1.4) billion in 2023. The increase was due to loss on extinguishment of debt of $344 million primarily associated with the full redemption of our 11.625%, 9.250%, 8.250%, and 7.25% Senior Notes, and $119 million inducement expense on the partial settlement of our 2025 Convertible notes in 2024 compared to loss on extinguishment of debt of $121 million during the same period in 2023. The increase was partially offset by a decrease of $146 million lower interest expense in 2024 compared to the same period in 2023, resulting from the 2024 refinancings.

**大意**：「扣除資本化利息後的利息費用淨額」增加 1.88 億，因為償債損失 3.44 億和可轉債誘導費用 1.19 億；部分被再融資節省的利息 1.46 億抵銷。

**你的判斷（61）**：＿＿＿

## 題目 25｜West Pharmaceutical（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：776.5 → 653.4（−123.1，−15.9%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/105770/000010577025000013/wst-20241231.htm)

### 第 62 段（p0244）

章節：Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY AND CAPITAL RESOURCES → Net Cash Provided by Operating Activities

> Net cash provided by operating activities decreased by $123.1 million in 2024, primarily due to a decline in operating results.

**大意**：營業現金流減少 1.231 億，主要因為營運結果下滑。

**你的判斷（62）**：＿＿＿

### 第 63 段（p0245）

章節：Item 7. MD&A → FINANCIAL CONDITION, LIQUIDITY AND CAPITAL RESOURCES → Net Cash Used in Investing Activities

> Net cash used in investing activities increased by $10.0 million in 2024, due to an increase in capital expenditures for additional manufacturing capacity to meet future customer demand.

**大意**：投資活動現金流出增加 1,000 萬，因為擴充產能的資本支出增加。

**你的判斷（63）**：＿＿＿

## 題目 26｜Royal Caribbean（2024 會計年度）：營業現金流

- **問題**：管理階層如何說明營業現金流的變動？
- **目標指標**：營業活動淨現金流入
- **數字**：4,477 → 5,265（+788，+17.6%），單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/884887/000088488725000050/rcl-20241231.htm)

### 第 64 段（p0473）

章節：Item 7. MD&A → Sources and Uses of Cash

> Net cash provided by operating activities increased by $0.8 billion to $5.3 billion for the year ended December 31, 2024, compared to cash provided of $4.5 billion for the same period in 2023. The increase was primarily driven by higher operating income in 2024 compared to the same period in 2023.

**大意**：營業現金流增加 8 億到 53 億，主要由營業利益增加帶動。

**你的判斷（64）**：＿＿＿

## 題目 27｜Devon Energy（2024 會計年度）：淨利

- **問題**：管理階層如何說明淨利的變動？
- **目標指標**：歸屬母公司股東的淨利
- **數字**：歸屬母公司 3,747 → 2,891（−856，−22.8%）；含非控制權益 3,782 → 2,942，單位百萬美元
- **期間**：2024-12-31 結束的年度，和 2023-12-31 結束的年度比較
- **來源**：[年報原文](https://www.sec.gov/Archives/edgar/data/1090012/000095017025022844/dvn-20241231.htm)

### 第 65 段（p0266）

章節：Item 7. MD&A → Production Volumes

> From 2023 to 2024, the change in volumes contributed to a $1.1 billion increase in earnings. The increase in volumes was primarily due to increased activity in the Delaware Basin and Eagle Ford as well as the Grayson Mill acquisition in the Rockies, which closed in the third quarter of 2024.

**大意**：2023 到 2024 年，產量變動使獲利增加 11 億；產量增加主要因為德拉瓦盆地和 Eagle Ford 的活動增加，以及收購 Grayson Mill。

**前後文**：同一節開頭說明，這些數字是在扣除歸屬非控制權益的獲利**之前**：

  > The following graph, discussion and analysis are intended to provide an understanding of our results of operations and current financial condition. To facilitate the review, these numbers are being presented before consideration of earnings attributable to noncontrolling interests. Analysis of the change in net earnings is shown below.

**你的判斷（65）**：＿＿＿

### 第 66 段（p0268）

章節：Item 7. MD&A → Realized Prices

> From 2023 to 2024, realized prices contributed to an approximately $700 million decrease in earnings. This decrease was due to lower unhedged realized oil, gas and NGL prices which decreased primarily due to lower WTI and Henry Hub index prices. Additionally, gas prices were impacted by expanded regional gas price differentials in the Delaware Basin driven by infrastructure constraints. Realized prices were strengthened by hedge cash settlements across all commodities.

**大意**：2023 到 2024 年，實現價格使獲利減少約 7 億，因為油、氣和天然氣液體價格下降；避險部分抵銷。

**你的判斷（66）**：＿＿＿
