# Microsoft 純 Parser 報表辨識修正

封存 Microsoft FY2025 10-K 的三張核心報表原先觸發 Missing supported table title。隔離版沿用唯一匹配的 XBRL 報表結構，只在送給 Parser 的 HTML 副本補標準表名，並將原表明示的月日與獨立年份欄組成日期。科目欄中的備抵數字保持可見，從 Parser 的數值標記中分離。原始 HTML 保留用於核對與引用。

停用 Company Facts，Microsoft 六項 R1 全部通過。逐列比較純 Parser 和 Company Facts 離線快照路徑的 Evidence ID、值、期間、單位、context 與原始引用。原三家公司兩路各 18/18。既有小計不一致的負向測試仍通過。未新增 LLM 或對外 API 呼叫。

重播：將既有 6B 與 Microsoft Holdout 的 source-cache.zip 解壓到本目錄的 inputs，再用專案 Python 執行 replay.py。新公司的泛化驗證不在本次測試範圍。
