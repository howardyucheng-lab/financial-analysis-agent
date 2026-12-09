# S3｜Starbucks 存貨單題整合驗收

執行結果為 Pass，範圍為離線整合。透過既有 S3 選題函式由封存 facts 觸發 Q_INV_001，再從封存的 10-K 與 Company Facts 重新驗證原表。重用 Stage 6C Adapter 及 Merger，從保存的語意排名重建 15 筆候選，逐筆核對與原保存評估候選一致。重播原始評估並重新執行會計口徑檢查及答案數值組裝。正式 S3 入口維持原狀，沒有新增 LLM、Embedding 或 SEC API 呼叫。

t0025-r008 已入選。2024-09-29 為 USD 1,777.3 百萬，2025-09-28 為 USD 2,185.6 百萬，年增 22.97%，各項均保留原表引用。p0487 屬現金流口徑，R2 仍為 unsupported，整題輸出 completed_with_gap。尚未重跑固定 18 題或線上呼叫。

重跑方式：在專案 Python 環境執行 python stage6c_inventory_pilot.py <repo_root> <output.json>。
