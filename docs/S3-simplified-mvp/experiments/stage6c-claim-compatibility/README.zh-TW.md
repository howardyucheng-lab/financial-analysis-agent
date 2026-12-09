# Stage 6C Claim-Level Compatibility 原型

本次為隔離的離線原型。原 Guard 在題目含 ending／period-end inventory 和 explain 時，先找整段 cash flow 或 working capital，命中即標不相容；後續 qualified 對 R2 覆寫狀態並移除引用。既有 indexed_classification 輸出 passage relevance、reason、limitation 和每 Requirement 的 status／evidence_indices／reason，沒有 claim-level schema。validate_and_register_requirements 負責狀態、ID 和缺口，接受 python_constraints；Final Answer 另檢查引用並保留 unconfirmed。

claim_guard.py 以 Pydantic 驗證主張結構，再檢查 ID、來源位置、逐字 quote、公司、期末日、科目及聲稱的會計口徑。partial 不升格為 supported。supported 需要額外人工審閱的完整 claim，LLM 自報 supported 或 explicit_claim 並不夠。這些檢查不證明 quote 蘊含結論，partial 也只是模型自報且待覆核，不能當作已驗證會計事實。

## 離線結果

11 個單元測試通過。shadow.py 使用已保存原文搭配明確標示為模擬的 claim：
- Walmart p0443：partial，保留引用及未分別量化限制。
- Starbucks p0487：聲稱現金流調整直接支持期末餘額時 unresolved。
- 一般政策：unresolved，因 fixture 的 explicit_claim 為 false。
- 模擬直接原因：加入人工覆核的同一份 claim 後 supported。

測試也涵蓋無效 ID、錯誤引用、期間／科目不符、未知口徑、缺少原文／來源、不同公司與 LLM 過度宣稱。shadow 的 claim 不是 LLM 實際輸出，不能作為新 Evaluator 的效果或跨公司泛化證明。本次 LLM、Embedding 呼叫均為 0。

## 尚未完成

1. 新 schema 尚未接入 indexed_classification，同一次呼叫的輸出成本及完整性尚未驗證。
2. 尚未檢查來源期間原始證據、已驗證數值、quote 與主張之間的語意支持。期間、帳戶與口徑目前是 claim 的結構化輸入，不可當成獨立事實。
3. 每項可能的部分證據在 R1 數值上下文及 R2 詞句中的關係仍需人工審核。多項 partial 的完整性不能單靠程式相加。
4. shadow 的 A 為原始 compatibility() 輸出，B 為模擬 claim，並非兩次真實模型 A/B，不可解讀為新舊模型比較。
5. 本原型未連接 Summary／正式流程，尚未完成實際 R2 Gap Registry 保留與 18 題回歸。

原始 Guard 保留。下次應在同一次既有 Evaluator 呼叫擴充 schema，保留 raw response 和索引映射，依固定輸入進行小量真實測試，並針對 quote 捏造、期間來源、不同公司與人工否決情況驗收。
