# Scope Review 凍結包 v2｜待核准

依專案開發者要求增加實際模型可見的比較期間，並凍結七組共九個候選。預期與模型輸入分開：

- [實際輸入](scope-review-frozen-inputs-v2.json)，SHA-256 `02886e76909938ce99720186821c69ea08de841fdb51c92d9f3fbf44020a2392`。
- [預期結果](scope-review-frozen-expected.json)，SHA-256 `8fc1ebcb5142094bea771c5f6937e8d08db605c21258171c97264fd2dc7767d4`。
- [逐題預期與原始證據](FROZEN-GOLDEN-REVIEW.zh-TW.md)。CAT p0342 mismatch／p0323 aligned；SBUX 與 KO 加合併來源上下文後為 aligned，但 Accounting Basis 與 Period 分別阻止原主張；Apple 美洲與 Microsoft 365 Commercial 為 partial；Microsoft 全公司為 aligned；IBM 單句未提供明確合併貢獻，先為 unknown。

Apple 模型輸入包含 Americas 與總營收的分部表摘要；Microsoft 模型輸入包含其部門歸屬，segment-only 使用相同明示上下文。IBM 的 Scope 開發獨立性限於可搜尋的專案紀錄；其 SEC 年報附件由 10-K 明示引用，可追溯至同 accession。不能證明未保存的歷史。七組的最終參考與具體輸入仍待專案開發者核准，核准前不呼叫 Sol。

`scope_review_runner.py` 是隔離的策略 B 小型模型 runner 草稿，要求精確輸入 SHA-256、使用共享 Ledger 與本輪 USD 0.15 雙重閘門、每題一次且無自動重試，記錄原始輸出與用量；索引映射與閘門三項離線模擬測試通過。實際財務語意仍需原文覆核。runner 只產生 Scope Review 與引用檢查，**尚未完成 Baseline／A／B 最終 Authorization 自動比較**；必須保留 Accounting Basis、Period Alignment 和既有 Python 限制，不能以 Scope 結果取代。
