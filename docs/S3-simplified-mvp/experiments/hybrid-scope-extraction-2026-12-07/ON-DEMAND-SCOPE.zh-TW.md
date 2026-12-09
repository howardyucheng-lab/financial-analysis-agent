# Deterministic Preloading + Batch On-demand｜離線原型

## 工作方式

實驗沿用保存的 CAT TextBlock、原文、表格、continuation、相鄰段落及既有名詞格式，建立本地 `scope-source-index-cat.json`；不呼叫 Sol。既有 `filing_scope_definitions()` 建立初始字典，並保留對應原文及來源。查核時將傳入的 section_path、風險訊號名稱及 Mini 提供的名稱正規化、聯集及去重，再查字典；未知名稱先做同 accession 的原文名稱匹配，合併為單次請求草稿。

本次風險訊號與 Mini 的接入以函式參數模擬，**沒有實際執行 Mini 或正式訊號流程**。語意檢索、上下文擴充尚未實作：名稱匹配找不到來源時輸出 unknown 和缺口。表格完整資料保留在本地 index，不會整張直接傳給模型；定義僅出現在表格的情況目前尚不能自動解決。候選僅取前三筆，其他筆數明示，因此不能保證召回。

## CAT BC-44

保存的 `p0342` section_path 指向 `Machinery, Power & Energy`；既有規則找回 CAT 原文：Caterpillar Inc. 及其子公司，**排除 Financial Products**（`html:div:1415`）。字典命中後不需呼叫 Sol。

既有函式是以確定性文字規則**擷取**定義，並不是完整的獨立語意驗證。因此此原型將它標為 `provisional`，而不是聲稱 `verified`；最終授權示例仍須獨立驗證後才允許使用。這次實驗展示的是跳過重複模型呼叫，不是宣稱自動驗證已完成。

## 未知範圍模擬

假設 Mini 提供 `Financial Products`，名稱匹配找到候選，產生單筆批次草稿；虛構 `Fictional Unknown Scope` 未找到來源，維持 `unknown` 和資訊缺口，不會預設為合併範圍。這些名稱為模擬輸入，並非新模型測試。字典衝突則保留 `conflicting` 並交人工覆核。

本次批次 Request JSON 經 `o200k_base` tokenizer 計為 **746 tokens**，採本地 Sol 輸入參考費率估算約 **USD 0.00373**，不含輸出、重試或實際計費。模型實際 tokenizer 和 API 封裝未確認，此數字是 Request 文字代理值，不是實際 API 用量。相比先前整份 CAT 草稿的 81,422 個代理 tokens，兩者內容量不同，不代表後續 Sol 正確率或完整覆蓋也相同。

## Validator 與邊界

離線 Validator 檢查固定欄位、型別、合法類別、同 accession 的來源位置與逐字引文；通過後仍只標 `provisional`，不能因 LLM 自報或引用存在就自動標為已核准。無效引用、未知、衝突均保留缺口；來源匹配不能驗證語意或財務範圍。

本次儲存的是隔離原型初始字典與請求草稿；尚未實作跨執行緒的正式持久化交易、人工核准介面、來源版本失效處理或已驗證狀態更新，也未整合正式 Scope Authorization。三項離線測試通過；未做線上模型測試，未修改正式 R1、RAG 排序、Scanner 或 B–E。詳細輸入和結果見 `scope-on-demand-results.json`。
