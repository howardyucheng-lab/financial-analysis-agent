# Stage 6C｜來源口徑離線回歸

本輪以既有的原表驗證結果與保存的模型引用做隔離重播。Walmart 的 Inventories 與 Costco 的 Merchandise inventories 依 US GAAP InventoryNet、資產負債表位置及時點 context 映射為同一口徑。測試不使用科目顯示名稱做比對。

逐句提供本助理依先前原文核對做的 provisional 來源標記，再執行 Guard。Walmart p0443 的並列線索維持 partial，Starbucks p0487 的模型 partial 改為 incompatible，p0648 的兩筆引文保留為 context。缺少來源覆核、期間不相符或引文捏造時均為 unresolved。三題原因缺口維持開放。

這些結果證明在提供來源標記時，程式可執行口徑約束。沒有驗證模型或程式能自行正確產生來源口徑，也沒有新增不同公司敘述的真實直接原因案例。來源標記只在測試輸入，Guard 無公司或段落 ID 判斷分支。沒有新增模型或 API 呼叫。正式流程未改動。

使用專案 Python 執行 replay.py，逐句結果見 result.json。
