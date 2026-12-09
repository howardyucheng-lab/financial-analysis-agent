# S3 MVP v1｜NVIDIA p0428 Router 離線診斷

2026-12-05。輸入為第一次 NVIDIA 營收即時執行的保存結果。沒有新增 API 呼叫或更動 Prompt、Router、正式流程。

## 已確認的資料流

R2 要求管理階層解釋合併營收變動。Mini 整題標為 partial，支持段落索引為 10、12；索引 12 對應 p0428。Mini 的段落 relevance 為 highly_relevant、link 的 source_basis 為 net_sales、role 為 partial。理由及 limitation 卻都指出它解釋的是分部營業利益變動，而非合併營收原因。原文說營業利益變動由營收成長等因素帶動，不能把因果方向反轉成營收成長的原因。

B2 的 T2 先將 R2 分到 sales，只會比對其明列的 ending_inventory、inventory_policy、operating_cash_flow_movement。Mini 輸出 net_sales，未命中衝突集合，T2 為 false。T3 只檢查 unknown，也為 false。保存的 routing 和本次離線 replay 完全一致。Sol 沒有被呼叫。

Mini 的 source_basis 枚舉無法表達分部營業利益；模型選了 net_sales，但其理由、原文又顯示 operating income。這是模型輸出的口徑標籤錯配，同時部分支持判斷也未遵循它自己寫出的限制。不能僅把錯誤歸於 Router：T2 接收到錯誤且已知的標籤，現有結構化欄位不足以讓 Router 看見實際主體。模型為何選用該標籤，現有紀錄無法確定。

因 p0428 同時符合 Mini 的 R2 引用索引、partial link 和 highly_relevant，cause_links 將它帶入；客觀檢查通過索引、原文及來源後，進入 Registry、R2 Evidence Authorization 和 Final Answer payload。最終模型未引用 p0428。這只能確認本次最後輸出未採用，不能確認省略的內部原因或保證每次都會排除。

## MVP 最小修正候選

讓既有 Mini Evaluator 的輸出能描述段落實際會計對象及與 R2 的關係，無法判斷時輸出 unknown。對尚未確認或與 Requirement 有疑慮的情況，沿用既有 B2 觸發 Sol 覆核。Python 僅檢查欄位、來源、索引、逐字引用和狀態一致性；不根據關鍵字直接否決段落。保留現有 partial、缺口及明確的來源範圍。

候選方案需先以 p0428、有效分部 partial、其他會計對象及缺失資料進行隔離回歸。p0428 不能再被當成合併營收原因，同時不能因分部身分刪除真正解釋分部營收的證據。修正尚未實作或驗證。

diagnosis.json 保存原文、模型欄位和 Router replay。python replay.py 可重現，新增模型呼叫 0。
