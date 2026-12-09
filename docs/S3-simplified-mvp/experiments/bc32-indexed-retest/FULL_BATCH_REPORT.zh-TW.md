BC-32 索引式輸出完整批次重測

## 結果

使用索引式 Schema 重跑觸發訊號選出的 11 道問題。Python 將候選段落編成 p1 至 p15，LLM 只輸出固定索引；Python 驗證索引完整、無重複與越界後，映射回原始 Evidence ID。

- 11/11 題完成 Passage Classification 與 Requirement Evaluation。
- 165/165 個 Passage 索引完整對應，無缺漏、重複或超界索引。
- 23 項 Requirements：17 supported、4 partial、2 unsupported、0 not_evaluated。
- 5 題 mechanically fully_answered，6 題保留缺口。此標記反映模型狀態與目前 Python 限制檢查，不等同人工確認語意正確。
- LLM 共 28,335 tokens，查詢 embedding 共 144 tokens。

此次完整重跑修復了 BC-32 已觀察到的 ID 遺漏與抄錯，根因仍無法回溯確認。完整原始輸出、回應 metadata 與逐題缺口見 batch-result.json 和各題 classification JSON。