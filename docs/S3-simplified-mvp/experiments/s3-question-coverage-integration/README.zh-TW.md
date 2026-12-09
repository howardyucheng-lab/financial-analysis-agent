# S3｜查核題覆蓋整合與 Coca-Cola 驗收

2026-12-05。以保存的 Coca-Cola 10-K、Company Facts 離線核對後，再以 KO 重新執行一鍵流程。沿用現有年報識別、iXBRL context、現金流表識別、表格 Parser、Registry、訊號公式及門檻。未修改 Evaluator、Router、Retrieval。

## 調節表與原表數值

在合併現金流量表選擇同公司、無維度、USD、相同年度 context 的列。起點限定 ProfitLoss（合併淨利），終點限定 NetCashProvidedByUsedInOperatingActivities。以原表呈現的括號／負號、scale、欄位期間及來源錨點保存各列；若表格、數值、period 或加總無法確認則保留 data_unavailable，不猜測。Coca-Cola 的 11 筆列包含起點、九個調節項與 OCF，合計 USD 7,408 million，與報表一致。以原表列作結構化輸出，不把 OCF 年增原因當作淨利至 OCF 的調節。

篩選的 NetIncomeLoss 是歸屬母公司股東淨利 USD 13,107 million，現金流調節起點 ProfitLoss 合併淨利 USD 13,137 million。報告將口徑分開標示。篩選所用的同公司、同 accession 與兩期財務事實已對照對應合併財報 iXBRL；16 筆匹配。兩期利息費用未能在已辨識的合併損益表匹配，保守排除並標記缺項；因此與前次相比有兩個利息訊號由 not_triggered 變為 unavailable。長期債務舊 Concept 仍缺，尚未將包含租賃相關名稱的 Concept 直接替代。

## 狀態與固定需求

沿用原 Registry 的 supported／partial／unsupported／not_evaluated 模型狀態，在每項缺口另記 category：not_implemented、data_unavailable、evidence_insufficient、evaluation_error。Q_DEBT_001 的 R3 在尚無實作時明確登記 not_evaluated／not_implemented；沒有靜默略過。固定需求未評估時保留缺口。Q_OCF_003 的原表數值與調節已核對，其兩項需求由結構化原表資料支持。

## 一鍵實際驗收

KO 最新 FY2025 與 FY2024 原始 10-K。13 個訊號為 1 triggered、9 not_triggered、3 unavailable。weak_cash_conversion 仍觸發，選出 Q_OCF_003。該題 R1／R2 均 supported、11 筆指標有原始來源，OCF 7.408B 與淨利調節加總一致。問題未再引用現金流年增的文字說明作為調節。另八題仍保留原先未完成財務映射的功能限制；這次只對實際觸發題進行線上驗收。

離線測試確認 11 筆原表、16 筆匹配與兩筆保守排除，模擬 Q_DEBT_001 的 R1／R2／R3 可分別標為 not_implemented／evaluation_error／not_implemented。既有 Registry 與數值組裝測試 8 項通過。線上重跑 Embedding 109,626 Tokens，估算 USD 0.002193，沒有模型呼叫。仍需多公司、跨報表格式回歸及人工覆核，未將長期債務候選 Concept 視為已通用驗證。
