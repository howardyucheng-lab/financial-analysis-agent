

### 2026-12-02 | BC-30 Python metric assembly

- Expected: Python remains authoritative for metric labels, values, units, periods and IDs; management explanations are separate evidence-linked items.
- Actual: added deterministic assembly and three saved-data regressions. Revenue preserves 2.79% alongside the separate reviewed approximately 3% filing statement; inventory keeps p0487's cash-flow limitation and unresolved cause; debt preserves seven metrics and cited financing rows. All three passed. Zero LLM/API calls.
- Evidence: docs/S3-simplified-mvp/experiments/bc30-summary-python-assembly/.
- Remaining gap: regression checks assembly and provenance wiring, not independently verified source facts or semantic correctness of the reviewed management explanation.


### 2026-12-02｜上游觸發選題批次回放

- 預期：批次入口直接讀取 Python 篩選與選題結果，逐題回放保存的 RAG 結果；缺少歷史結果的題目明確標示待執行。
- 實際：7 個觸發訊號產生 11 道不重複問題；4 道有保存結果並完成回放，7 道標示待執行。共用營收題保留兩個來源訊號。
- 驗證：離線回放，0 API 呼叫。
- 限制：本次沒有為 7 道新題執行檢索與分類。結果存於 experiments/s3-upstream-selection-replay/。

- Recorded BC-31 after the full 11-question S3 batch. Evidence classifications included p0487 as highly relevant for ending inventory and p0399 for net margin although their scope may not match. Debt retrieval used the cache without later table chunks. One-company result remains under human review.

- Created BC-32 for incomplete per-passage classifications in Requirement Evaluation. Four question outputs were rejected by ID coverage validation; requirements remain not_evaluated and gaps are preserved. Cause undetermined.
