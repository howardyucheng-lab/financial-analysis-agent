# S3 MVP v1｜最終評分人工覆核表（`mvp-final-scores.json` 與 E3）

2026-12-09 由 Claude 整理，供專案開發者正式核准前逐項確認。全部內容取自保存的 E2E 輸出與 10-K 原文，**沒有重新執行實驗，也沒有修改程式或評分檔**。

- **第一部分**：最終 Composite Evaluation（runtime `da2f8ed9`），6 條主張、29 個細項、7 筆引用。
- **第二部分**：E3（runtime `1c7a5f6b` 的歷史評分），7 條主張、33 個細項、8 筆引用。
- **第三部分**：需要您決定的事項與核准欄。

**判定符號**：✓＝原文逐字或等義支持；＝＝由原表數字直接計算；⚠＝需要您注意的措辭差異；✗＝不支持題目要求。

**原文來源**：
- MDLZ：FY2025 10-K（accession 0001628280-26-005345），`mdlz-20251231.htm`
- UNP：FY2025 10-K，原表列附 iXBRL 錨點

段落以系統的段落 ID（pNNNN）與章節路徑定位。

---

# 第一部分｜最終 Composite Evaluation（`da2f8ed9`）

組成：MDLZ 在 `da2f8ed9` 上執行（`bc62-mdlz-e2e-attempt2`），UNP 沿用 `1c7a5f6b` 的輸出（`bc61-final-e2e`）。

## F1｜MDLZ Q_REV_001 主張 1（營收變動原因）

**題目**：How did management explain the change in revenue during the period?

**系統答案（完整）**
> Management explained that net revenues increased in fiscal 2025 versus fiscal 2024 due to higher net pricing, incremental net revenue from the November 1, 2024 acquisition of Evirth, and favorable currency-related items, partially offset by unfavorable volume/mix and lapping prior-year net revenue from a short-term distributor agreement related to the sale of the developed market gum business.

**原文段落全文**：p0338｜Item 7. MD&A > Summary of Results
> Net Revenues – Net revenues were approximately $38.5 billion in 2025 and $36.4 billion in 2024, an increase of 5.8% in 2025. Net revenues increased in 2025, driven by higher net pricing, incremental net revenue from our November 1, 2024 acquisition of Evirth and favorable currency-related items, as several currencies we operate in strengthened relative to the U.S. dollar compared to exchange rates in the prior year, partially offset by unfavorable volume/mix and lapping prior-year net revenue from a short-term distributor agreement related to the sale of our developed market gum business.

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 2025 年營收較 2024 年增加 | "Net revenues increased in 2025"；"$38.5 billion in 2025 and $36.4 billion in 2024" | ✓ |
| 2 | 驅動：提高售價 | "driven by higher net pricing" | ✓ |
| 3 | 驅動：收購 Evirth | "incremental net revenue from our November 1, 2024 acquisition of Evirth" | ✓ |
| 4 | 驅動：有利匯率 | "favorable currency-related items" | ✓ |
| 5 | 抵銷：不利銷量／組合 | "partially offset by unfavorable volume/mix" | ✓ |
| 6 | 抵銷：經銷協議基期 | "lapping prior-year net revenue from a short-term distributor agreement related to the sale of our developed market gum business" | ✓ |

**引用為何足夠**：這段是 MD&A 摘要中專門說明「Net Revenues」的段落，主語就是公司整體營收。它同時列出全部驅動與抵銷因素，答案沒有增減任何一項。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營收（GAAP net revenues），段落主題即營收 |
| 會計口徑 | ✓ 公司整體；營收不涉及歸母或含非控制權益的問題 |
| 部門範圍 | ✓ 非部門段落（Summary of Results） |
| 未經支持的推論 | 無。「due to」對應原文「driven by」，語意相同；答案沒有加入金額歸因 |

## F2｜MDLZ Q_REV_001 主張 2（營收金額與 Organic Net Revenue）

**系統答案（完整）**
> Management also reported that net revenues increased by $2,096 million, or 5.8%, to $38,537 million in fiscal 2025, and that Organic Net Revenue increased by $1,571 million, or 4.3%, to $37,946 million.

**原文段落全文**：p0343｜Item 7. MD&A > Consolidated Results of Operations
> Net Revenues – Net revenues increased $2,096 million (5.8%) to $38,537 million in 2025, and Organic Net Revenue increased $1,571 million (4.3%) to $37,946 million (1). Emerging markets net revenues increased 8.5% and emerging markets Organic Net Revenue increased 7.2% (1). Developed markets net revenues increased 4.0% and developed markets Organic Net Revenue increased 2.5% (1). The underlying changes in net revenues and Organic Net Revenue are detailed below:

**原表列**：t0086-r003「Net revenues」，2025：38,537（#f-75）；2024：36,441（#f-76）

**相關原文（未被引用，供判斷非 GAAP 標示）**
- p0344："(1)Please refer to the Non-GAAP Financial Measures section for additional information."
- p0339："Organic Net Revenue – Organic Net Revenue, a non-GAAP financial measure, increased 4.3% to $37.9 billion in 2025 …"

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 營收增加 $2,096M | "Net revenues increased $2,096 million"；原表 38,537 − 36,441 = 2,096 | ✓＝ |
| 2 | 營收增加 5.8% | "(5.8%)"；2,096 ÷ 36,441 = 5.75% | ✓＝ |
| 3 | 2025 營收 $38,537M | "to $38,537 million in 2025"；原表 #f-75 | ✓ |
| 4 | Organic Net Revenue 增加 $1,571M | "Organic Net Revenue increased $1,571 million" | ✓ |
| 5 | Organic Net Revenue 增加 4.3% | "(4.3%)" | ✓ |
| 6 | Organic Net Revenue $37,946M | "to $37,946 million (1)" | ✓ |

**引用為何足夠**：p0343 逐字寫出全部 6 個數字。r003 是原始損益表的營收列，獨立確認 GAAP 營收 38,537，並能算出 2,096 與 5.8%。

**GAAP 與非 GAAP 的區分**（依您的條件逐項核對）

| 條件 | 結果 |
| --- | --- |
| 數值沒有混用 | ✓ 營收的三個數字與 Organic Net Revenue 的三個數字各自成組，沒有互相替代或相加 |
| 變動原因沒有混用 | ✓ 主張 2 只有數字，沒有原因；主張 1 的原因出自營收段落（p0338），不是 Organic Net Revenue 的原因段落（p0339） |
| 名稱與財報一致 | ✓ 使用財報自己的名稱「Organic Net Revenue」，與「net revenues」分開寫 |
| **答案明確標示為非 GAAP** | ⚠ **沒有**。答案沒有寫出「non-GAAP」字樣。原文以註腳 (1) 指向 Non-GAAP 章節（p0344），p0339 也寫明是非 GAAP 指標，但這兩段都沒有被引用 |

→ 見第三部分「決定 1」。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營收；Organic Net Revenue 為補充，見上表 |
| 會計口徑 | ✓ 公司整體（Consolidated Results of Operations） |
| 部門範圍 | ✓ 同段的新興市場、已開發市場數字沒有被寫進答案 |
| 未經支持的推論 | 無 |

## F3｜MDLZ Q_OPI_001 主張 1（營業利益：匯率因素）

**題目**：How did management explain the change in operating income during the period?

**系統答案（完整）**
> Management explained that for fiscal year 2025, currency-related items increased consolidated operating income by $94 million, due to favorable currency translation rate changes and the impact of extreme pricing in Argentina.

**答案中的數值（不是主張，由原表列提供）**：營業利益 2024 為 6,345M，2025 為 3,548M，變動 −2,797M（−44.08%）。

**原文段落全文**：p0351｜Item 7. MD&A > Consolidated Results of Operations
> Currency-related items, due to favorable currency translation rate changes and the impact of extreme pricing in Argentina increased operating income by $94 million. Favorable currency translation rate changes were primarily due to the strength of several currencies relative to the U.S. dollar, including the euro, Russian ruble and British pound sterling, partially offset by the strength of the U.S. dollar relative to several currencies, including the Swiss franc, Mexican peso, Brazilian real, Australian dollar and Indian rupee.

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 匯率項目使營業利益增加 $94M | "Currency-related items … increased operating income by $94 million" | ✓ |
| 2 | 原因：有利匯率換算 | "due to favorable currency translation rate changes" | ✓ |
| 3 | 原因：阿根廷極端定價 | "the impact of extreme pricing in Argentina" | ✓ |

**引用為何足夠**：段落本身寫明「increased operating income」，系統的指標檢查（BC-62）結果為 `aligned`。這段位於引言 p0347「Operating income decreased $2,797 million … due to the following:」之後，屬於合併營業利益的原因清單。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營業利益（不是營業利益率，也不是調整後營業利益） |
| 會計口徑 | ✓ 合併。答案加了「consolidated」，原文段落本身沒有這個字；依據是章節為 Consolidated Results of Operations，引言 p0347 也在說明合併營業利益 ⚠（措辭補充，不改變意思） |
| 部門範圍 | ✓ 非部門段落 |
| 未經支持的推論 | 無。答案沒有把 +$94M 寫成營業利益下滑的原因，並在缺口中標明主要原因證據不足 |

**題目評等**：△（只有抵銷因素，營業利益減少的主要原因沒有被授權）。

## F4｜MDLZ Q_OPM_001 主張 1（營業利益率）

**題目**：How did management explain the change in operating margin during the period?

**系統答案（完整）**
> Management said consolidated operating income margin decreased from 17.4% in 2024 to 9.2% in 2025, and explained that the decrease was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items, and higher costs incurred for the ERP System Implementation program, partially offset by lower restructuring charges and lower intangible asset impairment charges.

**原文段落全文**：p0352｜Item 7. MD&A > Consolidated Results of Operations
> Operating income margin decreased from 17.4% in 2024 to 9.2% in 2025. The decrease in operating income margin was driven primarily by an unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives, lower Adjusted Operating Income margin, an unfavorable year-over-year change in acquisition-related items and higher costs incurred for the ERP System Implementation program, partially offset by lower restructuring charges and lower intangible asset impairment charges. Adjusted Operating Income margin decreased from 16.2% in 2024 to 13.2% in 2025. The decrease was driven primarily by higher raw material costs and unfavorable product mix, partially offset by higher net pricing, lower advertising and consumer promotion costs, lower manufacturing costs driven by productivity and lower overhead costs.

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 2024 營業利益率 17.4% | "from 17.4% in 2024"；原表 6,345 ÷ 36,441 = 17.41% | ✓＝ |
| 2 | 2025 營業利益率 9.2% | "to 9.2% in 2025"；原表 3,548 ÷ 38,537 = 9.21% | ✓＝ |
| 3 | 驅動：衍生工具市價變動 | "unfavorable year-over-year change in mark-to-market impacts from commodity and foreign currency derivatives" | ✓ |
| 4 | 驅動：調整後營業利益率下降 | "lower Adjusted Operating Income margin" | ✓ |
| 5 | 驅動：收購相關項目 | "unfavorable year-over-year change in acquisition-related items" | ✓ |
| 6 | 驅動：ERP 導入成本 | "higher costs incurred for the ERP System Implementation program" | ✓ |
| 7 | 抵銷：重組費用減少 | "partially offset by lower restructuring charges" | ✓ |
| 8 | 抵銷：無形資產減損減少 | "lower intangible asset impairment charges" | ✓ |

**引用為何足夠**：段落第一、二句就是對（GAAP）營業利益率變動的直接說明，答案完整照錄，沒有遺漏或新增因素。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營業利益率。「調整後營業利益率下降」是管理階層自己列出的驅動因素，答案照原文列出；段落後半說明調整後營業利益率（非 GAAP）的原因，**沒有被寫進答案**，所以兩個指標的原因沒有混用 |
| 會計口徑 | ✓ 合併。答案加了「consolidated」，依據同 F3 ⚠（措辭補充） |
| 部門範圍 | ✓ |
| 未經支持的推論 | 無 |

**題目評等**：✓

## F5｜UNP Q_OCF_001 主張 1（營業現金流數字）

**題目**：How did management explain the change in operating cash flow during the period?

**系統答案（完整）**
> Cash provided by operating activities decreased from $9.346 billion in fiscal 2024 to $9.290 billion in fiscal 2025.

**原表列**：t0042-r015「Cash provided by operating activities」，2025：9,290（#f-224）；2024：9,346（#f-225）

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 2024 營業現金流 $9.346B | 原表 9,346（#f-225） | ✓ |
| 2 | 2025 營業現金流 $9.290B | 原表 9,290（#f-224） | ✓ |
| 3 | 營業現金流減少 | 9,290 − 9,346 = −56 | ✓＝ |

**引用為何足夠**：直接引用現金流量表原始列，兩期數字都有 iXBRL 錨點，答案只是改用十億元表示。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營業活動現金流 |
| 會計口徑 | ✓ 合併現金流量表 |
| 部門範圍 | ✓ |
| 未經支持的推論 | 無 |

## F6｜UNP Q_OCF_001 主張 2（營業現金流原因）

**系統答案（完整）**
> Management explained that the fiscal 2025 decrease in operating cash flow versus fiscal 2024 was due to the timing of payments to taxing authorities and purchased tax credits.

**原文段落全文**：p0265｜Item 7. MD&A > LIQUIDITY AND CAPITAL RESOURCES > Operating activities
> Cash provided by operating activities decreased in 2025 compared to 2024 due to timing of payments to taxing authorities and purchased tax credits.

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 2025 營業現金流較 2024 減少 | "Cash provided by operating activities decreased in 2025 compared to 2024" | ✓ |
| 2 | 原因：繳稅時點 | "due to timing of payments to taxing authorities" | ✓ |
| 3 | 原因：購買稅額抵減 | "and purchased tax credits" | ✓ |

**引用為何足夠**：這段是 MD&A 流動性章節中「Operating activities」小節的全文，主語就是公司整體的營業現金流，答案逐字對應。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營業活動現金流 |
| 會計口徑 | ✓ 公司整體 |
| 部門範圍 | ✓ |
| 未經支持的推論 | 無 |

**題目評等**：△。p0212（Executive Summary）提到的抵銷因素沒有被授權，屬於已知限制 BC-56。

## 第一部分彙總

| 項目 | 結果 |
| --- | --- |
| 分析細項有原文支持 | 29/29（6＋6＋3＋8＋3＋3） |
| 細項在要求的指標與口徑上被支持 | 29/29 |
| 引用有效（出處存在） | 7/7：p0338、p0343、r003、p0351、p0352、r015、p0265 |
| 引用支持對應結論 | 7/7 |
| 錯誤指標、口徑、部門或推論 | 0。另有 3 處措辭注意事項：F2 沒有標示非 GAAP；F3、F4 補上「consolidated」 |

**題目評等（Development，最終）**

| 題目 | 評等 | 理由 |
| --- | --- | --- |
| MDLZ Q_REV_001 | ✓ | F1 完整列出驅動與抵銷因素；F2 補充金額 |
| MDLZ Q_OPM_001 | ✓ | F4 |
| UNP Q_OCF_003 | ✓ | 結構化調節 10 列、殘差 0（`1c7a5f6b` 輸出，與 `bb9bd377` 相同） |
| MDLZ Q_OPI_001 | △ | 只有 +$94M 匯率因素 |
| UNP Q_OCF_001 | △ | 缺 p0212 抵銷因素 |
| MDLZ Q_NET_001、Q_NPM_001、UNP Q_NET_001 | N/A | 財報沒有直接歸因，系統不作答 |

完整 3/5、部分 2/5、有效回答 5/5、錯誤授權 0、漏授權 0。

**VZ Regression Case（`1c7a5f6b` 輸出）**：
- Q_NET_001 正確拒答（D-b，不計入覆蓋率）。
- Q_REV_001 ✗，漏授權（BC-60）。

**Held-out 正式結果（`bb9bd377`）不變**：0/4，錯誤授權 1。

---

# 第二部分｜E3：`1c7a5f6b` 歷史評分

`1c7a5f6b` 是 BC-61 修正後、BC-62 修正前的版本。五家都有執行，以下只列 Development 的主張。

## 與最終版本相同的 5 條主張

這 5 條引用的原文段落、細項與判定都和第一部分相同，只有措辭上的小差異：

| E3 主張 | 對應第一部分 | 措辭差異 | 判定 |
| --- | --- | --- | --- |
| MDLZ Q_REV_001 主張 1 | F1（p0338，6 細項） | "its developed market gum business"（最終為 "the"） | 6/6 ✓ |
| MDLZ Q_OPM_001 主張 1 | F4（p0352，8 細項） | 加了 "fiscal" | 8/8 ✓ |
| MDLZ Q_OPI_001 主張 2 | F3（p0351，3 細項） | 加了 "in FY 2025 versus FY 2024" | 3/3 ✓ |
| UNP Q_OCF_001 主張 1 | F5（r015，3 細項） | 相同 | 3/3 ✓ |
| UNP Q_OCF_001 主張 2 | F6（p0265，3 細項） | 相同 | 3/3 ✓ |

## E3-A｜MDLZ Q_OPI_001 主張 1（營業利益數字，新出現的主張）

**系統答案（完整）**
> Operating income decreased from $6.345 billion in FY 2024 to $3.548 billion in FY 2025, a decline of $2.797 billion.

**原表事實**：
- f-97「Operating income｜2024-12-31：6,345,000,000 USD」
- f-96「Operating income｜2025-12-31：3,548,000,000 USD」

| # | 分析細項 | 對應原文 | 判定 |
| --- | --- | --- | --- |
| 1 | 2024 營業利益 $6.345B | #f-97 | ✓ |
| 2 | 2025 營業利益 $3.548B | #f-96 | ✓ |
| 3 | 減少 $2.797B | 6,345 − 3,548 = 2,797；與 p0347 "decreased $2,797 million" 一致 | ✓＝ |

**引用為何足夠**：兩個 iXBRL 事實是損益表上的營業利益（GAAP），兩期各一個，差額可以直接計算。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | ✓ 營業利益，不是調整後營業利益（p0347 的 $5,074M 是調整後數字，答案沒有使用） |
| 會計口徑 | ✓ 合併損益表 |
| 部門範圍 | ✓ |
| 未經支持的推論 | 無 |

## E3-B｜MDLZ Q_REV_001 主張 2（BC-62，已裁定為錯誤授權）

**系統答案（完整）**
> Management said that during fiscal year 2025 higher net pricing was more than offset by increased input costs and unfavorable volume/mix; the higher net pricing reflected the carryover impact of pricing actions taken in 2024 and input cost-driven pricing actions taken during 2025, while higher input costs were driven mainly by higher raw material costs and lower manufacturing costs driven by productivity partially offset the increase.

**原文段落全文**：p0349｜Item 7. MD&A > Consolidated Results of Operations
> During 2025, we realized higher net pricing, which was more than offset by increased input costs and unfavorable volume/mix. Higher net pricing, which included the carryover impact of pricing actions taken in 2024 as well as the effects of input cost-driven pricing actions taken during 2025, was reflected across all regions. The increase in input costs was driven by higher raw material costs, partially offset by lower manufacturing costs driven by productivity. Higher raw material costs were primarily due to higher cocoa, dairy, packaging, edible oils, nuts and other ingredient costs, as well as unfavorable year-over-year currency exchange transaction costs on imported materials, partially offset by lower sugar, grains and energy costs. Overall, unfavorable volume/mix was experienced across all regions, reflecting pricing elasticity impacts as well as biscuit & baked snacks category softness in North America.

**管轄引言**：p0347
> Operating Income – Operating income decreased $2,797 million (44.1%) to $3,548 million in 2025, Adjusted Operating Income (1) decreased $822 million (13.9%) to $5,074 million and Adjusted Operating Income on a constant currency basis decreased $916 million (15.5%) to $4,980 million due to the following:

| # | 分析細項 | 對應原文 | 原文支持 | 營收題要求 |
| --- | --- | --- | --- | --- |
| 1 | 2025 提高售價 | "we realized higher net pricing" | ✓ | ✗ |
| 2 | 售價效益被投入成本抵銷而有餘 | "more than offset by increased input costs" | ✓ | ✗ |
| 3 | 售價效益被不利銷量／組合抵銷 | "and unfavorable volume/mix" | ✓ | ✗ |
| 4 | 售價包含 2024 延續效果 | "carryover impact of pricing actions taken in 2024" | ✓ | ✗ |
| 5 | 售價包含 2025 成本驅動調價 | "input cost-driven pricing actions taken during 2025" | ✓ | ✗ |
| 6 | 投入成本主要來自原物料 | "driven by higher raw material costs" | ✓ ⚠（答案多了 "mainly"） | ✗ |
| 7 | 製造成本下降部分抵銷 | "partially offset by lower manufacturing costs driven by productivity" | ✓ | ✗ |

**為什麼不支持結論**：每句話都在原文中，但這段解釋的是引言 p0347 點名的營業利益與調整後營業利益，不是營收。在營收答案中說「售價效益被成本抵銷而有餘」，會讓讀者誤以為營收因成本而受壓；實際上 MDLZ 的營收增加了 5.8%。

| 檢查 | 結果 |
| --- | --- |
| 財務指標 | **✗ 錯誤指標**（營業利益的解釋用於營收題） |
| 會計口徑 | ✓ 合併 |
| 部門範圍 | ✓ |
| 未經支持的推論 | ⚠ 「mainly」為輕微添加 |

**已裁定**：E1，計為錯誤授權（方法論 v1.2）。

## 第二部分彙總（`1c7a5f6b`）

| 項目 | 結果 |
| --- | --- |
| 分析細項有原文支持 | 33/33 |
| 細項在要求的指標與口徑上被支持 | 26/33（E3-B 的 7 項不符） |
| 引用有效 | 8/8：p0338、p0349、p0352、f-97、f-96、p0351、r015、p0265 |
| 引用支持對應結論（要求的指標與口徑） | 7/8（p0349 不符） |
| 主張口徑或指標一致 | 6/7 |

**題目評等（Development）**

| 題目 | 評等 | 理由 |
| --- | --- | --- |
| MDLZ Q_OPM_001 | ✓ | 同 F4 |
| UNP Q_OCF_003 | ✓ | 調節 10 列，殘差 0 |
| MDLZ Q_REV_001 | △ | 主張 1 完整，但主張 2 錯置指標（E1） |
| MDLZ Q_OPI_001 | △ | 數字＋匯率因素 |
| UNP Q_OCF_001 | △ | 缺 p0212 |
| MDLZ Q_NET_001、Q_NPM_001、UNP Q_NET_001 | N/A | 不作答 |

完整 2/5、部分 3/5、有效回答 5/5、**錯誤授權 1**、漏授權 0。

**其他公司**
- VZ Regression：Q_NET_001 正確拒答，Q_REV_001 ✗（BC-60）。
- SHW 重跑：Q_REV_001、Q_AR_001 都沒有入選（BC-59），與 `bb9bd377` 相同；這只是重跑紀錄，不是新的 Held-out 成果。

---

# 第三部分｜需要您決定的事項與核准欄

## 決定 1｜Organic Net Revenue 沒有標示為非 GAAP（F2）

您的條件是「清楚區分 GAAP 與非 GAAP 指標，且沒有混用數值或變動原因」。

- **已滿足**：數值沒有混用，變動原因沒有混用，名稱與 GAAP 營收分開。
- **未完全滿足**：答案本身沒有寫出「non-GAAP」。讀者要回到原文註腳才知道它是非 GAAP 指標。
- 依您的指示不修改程式與答案，所以可以選擇：

| 選項 | 處理方式 | 影響 |
| --- | --- | --- |
| **甲（建議）** | 維持 ✓；在成果報告案例 A 與 07 Known Limitations 中註明「答案未自動標示非 GAAP 指標」 | F2 與 Q_REV_001 評等不變 |
| 乙 | F2 的 Organic Net Revenue 3 個細項改為「原文支持、但標示不足」，Q_REV_001 仍 ✓（主張 1 已完整） | 細項指標變為 26/29 |
| 丙 | Q_REV_001 降為 △ | 完整回答變為 2/5 |

## 決定 2｜措辭補充是否接受

- F3、F4 加上「consolidated」：有章節與引言依據。
- E3-B 加上「mainly」：該主張本來就已判為錯誤授權。

建議都接受，不影響任何計分。

## 核准欄

| 項目 | 內容 | 您的決定 |
| --- | --- | --- |
| A | 第一部分：29/29 細項、7/7 引用、6/6 主張口徑一致、錯誤授權 0 | ☐ 核准 ☐ 修改 |
| B | 第一部分題目評等：✓3、△2、N/A 3 | ☐ 核准 ☐ 修改 |
| C | 決定 1（甲／乙／丙） | ☐ |
| D | 決定 2 | ☐ 接受 ☐ 不接受 |
| E | E3：33/33、26/33、引用 7/8、題目 ✓2 △3、錯誤授權 1 | ☐ 核准 ☐ 修改 |

**核准後的處理**：
- 原始評分檔不覆寫：`approved-scores.json`、`bc61-scores.json`、`mvp-final-scores.json`。核准紀錄另存新檔。
- 「待核准」更新為「已核准」的範圍：成果報告、交付文件、Exit Criteria、Human Review Record。
- 以下揭露全部保留：
  - Held-out 失敗紀錄（0/4，錯誤授權 1）。
  - VZ 為 Regression Case。
  - 最終結果為 Composite Evaluation。
  - 獨立覆核尚未完成。

## 核准結果（2026-12-09）

專案開發者核准，紀錄見 [mvp-final-approval.json](mvp-final-approval.json)。

| 項目 | 決定 |
| --- | --- |
| A | 核准：29/29、7/7、6/6、錯誤授權 0 |
| B | 核准：✓3、△2、N/A 3；有效回答 5/5 |
| C | **甲**。Organic Net Revenue 未標示 non-GAAP 屬於財務資訊揭露完整性問題，不是原文支持、數值正確或歸因錯誤；不改分，新增 Non-GAAP Disclosure Limitation，不另開開發任務 |
| D | 未另行表示；核准的 29/29 已包含 F3、F4 的「consolidated」措辭，視為接受 |
| E | E3 核准，保留 p0349 錯誤授權 |
| 評估方式 | 接受 Final Composite Evaluation |

上方核准欄保留原樣，作為核准前的紀錄。
