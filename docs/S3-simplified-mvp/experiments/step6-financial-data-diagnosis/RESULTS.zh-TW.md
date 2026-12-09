# S3 MVP｜Step 6 PEP／JNJ 財務數據缺失根因診斷

2026-12-07。以保存的 FY2025 10-K、前一年度封面、Company Facts、歷史驗收及 Step 5 凍結程式離線追查。PEP 使用 accession `0000077476-26-000007`，兩期截至 2024-12-28、2025-12-27。JNJ 使用 accession `0000200406-26-000016`，兩期截至 2024-12-29、2025-12-28。下文金額皆依 **FY2024 → FY2025、USD 百萬** 排列。

**優先可修的是 PEP 營業現金流的分頁報表定位，以及 JNJ 已驗證營收在異常訊號入口的 Concept Mapping。** 其餘科目分別涉及較廣的應收款口徑、附註定位、附註維度、利息列名或合併營業利益來源不足。診斷與修正建議均未送入正式計算。

## 資料流核對

依序檢查 `CONCEPTS` 指定 Concept、Company Facts USD 候選、年度及截止日、10-K accession、原報表及列、合併 iXBRL context、標籤、數值、來源錨點，再核對篩選及題庫依賴。兩家公司本輪 `excluded_facts` 皆為空。已匯入後未通過的案例可追到原表定位、列或會計口徑，沒有觀察到最新候選因 accession 或精確截止日被二次排除。歷史資料庫有同名 Concept，與本申報有符合條件的量是兩個不同檢查。`source-trace.json` 保存各 Concept 候選、原表來源、維度、現行診斷及隔離探針。

## PEP

| 目標科目 | Company Facts 與原表 | 排除環節、是否合理及處理 |
| --- | --- | --- |
| 營業現金流 | 既有 `NetCashProvidedByUsedInOperatingActivities` 兩期合格，與合併現金流量表第 31 表「Net Cash Provided by Operating Activities」 **12,507 → 12,087** 一致，f-232／f-231。融資小計在第 33 表，f-295／f-294，和營業小計使用相同兩期無維度年度 context。 | **原表定位不足。** 單表規則要求三小計同表。分頁規則只看最近非空標題，PEP 第 31 表前首先讀到「(in millions)」，跳過更前面且屬同一標題區塊的「Consolidated Statement of Cash Flows」。因此 `validate_facts()` 找不到合併現金流量表。隔離探針只提供正確第 31 表位置，原有金額、context、單位和錨點檢查即驗過兩期。建議在既有分頁定位中有限辨識同一標題區塊的日期、公司名稱及單位行，保留唯一性和續頁 context 條件。 |
| 應收款 | 目標 `AccountsReceivableNetCurrent` 在保存 Company Facts 無 USD 序列。兩期有 `AccountsNotesAndLoansReceivableNetCurrent` **10,333 → 11,506**，合併資產負債表第 35 表「Accounts and notes receivable, net」f-314／f-313。附註 15 第 102 表列出交易應收毛額 **8,487 → 9,265**、其他應收 **2,202 → 2,471**、合計備抵 **356 → 230**。 | **Mapping 缺口且口徑較廣。** 匯入器固定讀取舊 Concept，未建立替代候選；現有列名探索也沒有應收款別名。用較廣 Concept 做隔離原表檢查可通過，但合計涵蓋其他應收，附註未單列交易應收的淨額。維持目前缺口。若產品明確接受廣義流動應收款，可另審來源綁定對應並揭露口徑，避免默認與交易應收淨額等價。 |
| 一年內到期長債 | Company Facts 的 `LongTermDebtCurrent` 有歷史紀錄，本申報兩期沒有合格年度候選。主表第 35 表 `DebtCurrent`「Short-term debt obligations」 **7,082 → 6,861**（f-344／f-343）包括商業票據與其他借款。附註 8 第 82 表「Current maturities of long-term debt」另列 **4,004 → 4,030**（f-1983／f-1982），另有同額扣減列 f-2024／f-2023。 | **原表定位與附註維度限制。** 精確列名在附註，現有 debt 列名探索只查資產負債表；四個附註錨點均設定 `LongtermDebtTypeAxis`，被無維度 context 防護排除。排除短債合計合理。採用附註需要驗證具體到期成員、跨列一致性及同申報來源，建議延後。 |
| 利息費用（BC-46） | `InterestExpense` **919 → 1,121** 與合併損益表第 27 表 f-112／f-111 一致。原列為「Net interest expense and other」。 | **會計口徑不一致。** `validate_facts()` 原表列名檢查如預期拒絕，既有處理維持。 |

## JNJ

| 目標科目 | Company Facts 與原表 | 排除環節、是否合理及處理 |
| --- | --- | --- |
| 營收 | `Revenues` 有歷史資料，本申報無兩期合格候選。`RevenueFromContractWithCustomerExcludingAssessedTax` **88,821 → 94,193** 與合併損益表第 76 表「Sales to customers」f-161／f-160 完全相符。現行固定題 `Q_REV_001` 數值 R1 已驗過。 | **篩選入口的 Concept Mapping 缺口。** `annual_facts_partial()` 尚只讀取 `Revenues`，無法使用已支援的原表營收列。建議建立同申報、可人工核准的候選，沿用既有期間與原表驗證。修復營收仍無法獨力補足依賴營業利益的訊號。 |
| 營業利益 | `OperatingIncomeLoss` 有較早資料，本申報兩期無合格候選。合併損益表第 76 表從各成本費用、利息、其他收入費用及重組項目走到「Earnings before provision for taxes on income」 **16,687 → 32,581**（f-191／f-190）。第 76 表沒有可直接比對的合併營業利益小計。 | **來源資訊不足。** 稅前利益含利息及其他項目，若替換將改變會計口徑。維持缺口，不以倒推值或部門指標補造。 |
| 歸母淨利（歷史缺項） | `NetIncomeLoss` **14,066 → 26,804** 與合併損益表第 76 表「Net earnings」f-203／f-202 相符。 | **舊版原表定位不足，凍結版已恢復。** 舊辨識要求損益表含營業利益小計；凍結版可依合併損益表標題及其他三個科目定位。現行篩選兩期可用。 |
| 營業現金流（歷史缺項） | `NetCashProvidedByUsedInOperatingActivities` **24,266 → 24,530** 與合併現金流量表第 82 表「Net cash flows from operating activities」f-388／f-387 相符，融資小計在第 84 表 f-457／f-456。 | **舊版原表定位不足，凍結版已恢復。** 現行分頁定位接納第 82 表。現金流調節題 `Q_OCF_003` 仍屬獨立限制，原表起點用 `NetIncomeLoss`，現行調節函式要求 `ProfitLoss`；OCF 金額可用不代表調節已驗證。 |
| 利息費用 | `InterestExpense` 有歷史資料，本申報兩期無合格候選。`InterestExpenseNonoperating` **755 → 971** 與第 76 表「Interest expense, net of portion capitalized (Note 4)」f-182／f-181 相符。利息收入另列 f-179／f-178。 | **Concept Mapping 與列名防護兩重缺口。** 匯入器未查替代 Concept。以相同兩期候選做原表隔離驗證，現行 `standalone_interest_label()` 仍因尾端 `(Note 4)` 拒絕；單獨探針確認沒有該附註標示的已支援列名可通過。會計師若接受扣除資本化後的費用口徑，可用既有人審對應，有限去除經確認的附註標示後再套原規則。暫時保留缺口，也不更動 BC-46。兩項保障訊號仍另缺營業利益。 |
| 一年內到期長債 | Company Facts `LongTermDebtCurrent` 兩期合格 **1,749 → 2,000**，與附註 7 第 124 表「Less current portion」f-1186／f-1185 相符，兩個 context 均無維度。資產負債表第 74 表的「Loans and notes payable」f-109／f-108 為 `ShortTermBorrowings` **5,983 → 8,495**；敘述型的約數短債合計亦是較廣口徑。 | **原表位置限制。** 既有 `validate_facts()` 只在資產負債表找 `LongTermDebtCurrent`，未接受長債附註。排除主表短債合計合理。若要補驗，可針對可追溯的同申報長債附註，核對無維度期末 context、逐期 Company Facts 與「長債小計減流動部分等於非流動長債」後，由既有人審機制承接。本輪無修改。 |

所有錨點的完整來源 URL、原文列名、iXBRL 單位與期間均在 [逐科目來源紀錄](source-trace.json)。

## 13 項訊號的依賴與可用性

表列為 **Step 5 凍結程式＋保存資料實跑**。可用代表數值足以運算，觸發依現行門檻。缺失科目列於狀態後，期別詳見來源紀錄。末欄為自動題庫的直接題；括號為有條件題。

| 異常訊號 | 核心依賴 | PEP | JNJ | 查核題 |
| --- | --- | --- | --- | --- |
| operating_margin_deterioration | 營業利益、營收 | 未觸發 | 缺營業利益、營收 | Q_OPM_001 |
| net_margin_deterioration | 歸母淨利、營收 | 未觸發 | 缺營收 | Q_NPM_001 |
| revenue_profit_divergence | 營收、營業利益、歸母淨利 | 觸發 | 缺營收、營業利益 | Q_REV_001（Q_OPI_001、Q_NET_001） |
| weak_cash_conversion | 當期 OCF、歸母淨利 | 缺 OCF | 未觸發 | Q_OCF_003 |
| cash_conversion_deterioration | 兩期 OCF、歸母淨利 | 缺 OCF | 觸發 | Q_NET_001、Q_OCF_001、Q_OCF_003 |
| income_cash_flow_divergence | 兩期 OCF、歸母淨利 | 缺 OCF | 未觸發 | Q_NET_001、Q_OCF_001、Q_OCF_003（Q_OCF_002） |
| receivables_outgrow_revenue | 應收款、營收 | 缺應收款 | 缺營收 | Q_AR_001、Q_REV_001 |
| inventory_outgrows_revenue | 存貨、營收 | 未觸發 | 缺營收 | Q_INV_001、Q_REV_001（Q_OCF_002、Q_INV_002） |
| low_current_ratio | 當期流動資產、流動負債 | 觸發 | 未觸發 | Q_CA_001、Q_CL_001 |
| current_ratio_deterioration | 兩期流動資產、流動負債 | 未觸發 | 未觸發 | Q_CA_002、Q_CL_002 |
| low_interest_coverage | 當期營業利益、利息費用 | 缺利息費用 | 缺營業利益、利息費用 | 無直接自動題 |
| interest_coverage_deterioration | 兩期營業利益、利息費用 | 缺利息費用 | 缺營業利益、利息費用 | Q_OPI_001、Q_INT_001 |
| cash_flow_debt_deterioration | OCF、流動長債、非流動長債 | 缺 OCF、流動長債 | 缺流動長債 | Q_OCF_001、Q_DEBT_001 |

PEP 歷史原始篩選為 **8／13** 可計算，包含當時錯用的利息口徑；BC-46 後本輪為 **6／13**，其中 2 項觸發，選出 5 題。JNJ 從歷史 **2／13** 增為 **5／13**，其中 1 項觸發，選出 3 題。歷史 JNJ 的固定題是另行補測。以上均為保存來源離線結果，沒有納入任何建議修正的假設覆蓋率。[PEP 重播](PEP-offline.json) · [JNJ 重播](JNJ-offline.json)

本輪新增 SEC、Embedding、Mini、Sol 呼叫均為 0。Step 5 的 60 份正式程式與設定雜湊全數符合 `510d530ba595fbbae6ab130babf22987ddd90bfbcd28605bd961fb1dcb029dc8`，既有 177 項測試紀錄完整保留。到此結束診斷，等待決定是否採用個別修正，以及是否結束 S3 核心功能開發。
