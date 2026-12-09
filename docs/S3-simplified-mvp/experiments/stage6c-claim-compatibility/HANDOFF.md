# Handoff

claim_guard.py 是隔離版 deterministic validation，test_claim_guard.py 是 11 項離線單元測試，shadow.py 與 shadow-results.json 保存四類固定輸入。重跑使用專案 Python：python -m pytest -q test_claim_guard.py；python shadow.py。原文引用以來源段落逐字比對，格式轉換不得自行忽略數值、負號或期間。

下一步在同一個 indexed_classification 呼叫中擴充 claim schema，保存原始 JSON、模型版本與 input／output tokens。用固定輸入測 Walmart p0443、Starbucks p0487、一般政策及另一家公司直接／不直接說明。從已驗證財務資料取得 period／account 期望，識別未知的 source period，不能用 LLM 的同一欄作自我驗證。逐次檢查 missing quote、虛構引用和未獨立確認 supported 的 fail-closed 行為，對照 Stage 6C 最終答案與 Registry。固定 Top 15；p0443 尚未在現有排序進入 Top 15，因此其 fixture 只是口徑測試。
