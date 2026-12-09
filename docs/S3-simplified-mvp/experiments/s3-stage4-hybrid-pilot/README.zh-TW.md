# S3 Stage 4｜Requirement-driven Hybrid Retrieval 三題 Pilot

狀態：部分完成，尚不適合驗收為完整 Hybrid Pipeline。

使用 SBUX FY2025 原始 HTML、1,185 段快取及同一文件範圍。結構化路徑讀取原表列、iXBRL concept 與非維度 context，依 Current assets／Current liabilities 標題和 Total current assets／Total current liabilities 小計界定區塊。OCF 依 NetCashProvidedByUsedInOperatingActivities concept 及合併現金流量表定位。這些規則未使用 Golden Evidence ID 選取。

| 題目 | A15 人工核對證據 | Hybrid15 | 觀察 |
|---|---|---|---|
| Q_OCF_001 | 1/2 | 1/2 | 金額列保留；p0487 未在語意路徑前五段，也未入選 |
| Q_CA_001 | 6/6 | 6/6 | 原表結構找出六筆，與 A 的必要證據相同 |
| Q_CL_001 | 7/7 | 7/7 | 原表結構找出七筆，與 A 的必要證據相同 |

結果依既有人工核對的代表證據計數，非完整 Requirement Evaluation。三題均沒有發現已核對證據的新增流失；未完成全量替代證據和語意支持獨立評估，不宣稱沒有其他回歸。

Q_OCF 語意查詢為題庫 R2 原文，Paragraph 前五名包含 Cash Flows 等標題與背景，沒有 p0487。Hybrid 使用這五個語意候選與結構化金額列，再依 A 的排名補位。這說明僅增加 Requirement 查詢和語意路徑，這次未改善原因說明的召回。

重要限制：
- Table footnote 的跨類型回退尚未實作，因此 Semantic Track 未完整達到要求。
- 未執行現有 LLM Evidence Evaluation，故候選匹配不代表 supported，也無法宣稱完整 Requirement Coverage。
- 原表匹配目前以同一份 HTML 的 table/row 位置對應快取 ID，尚未完整驗證表格列文字、數值、單位與 context 的逐欄一致性；流量期間起訖及年度同口徑尚需核對。
- global fill 沿用 A，可再次帶入 section 錯置的非流動列，不能視為已解決 Evidence Integrity。
- 類型內排名使用既有向量，沒有保留本次 Query Embedding 向量，重跑需再次呼叫 API。
- 沒有足夠實驗證據判定 Structured Retrieval 整體精確度優於向量表格排序；僅可說此次依原表區塊取得 6/6 與 7/7 指定列。

Embedding API 1 次、16 tokens，無 LLM 呼叫。完整候選與匹配記錄見 result.json。實驗程式 stage4_pilot.py 保存於本目錄。禁止部署或推廣，待補齊跨類型回退與獨立評估後重新比較。
