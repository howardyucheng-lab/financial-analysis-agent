# S3 MVP｜正式驗收準備

基準日期 2026-12-06。正式驗收以現行股票代碼入口、原表驗證、訊號選題、B2 路由與 Python 報告為準。R1 映射覆蓋 **15/15**，合計 31 個執行需求，其中題庫保存 29 項、Q_OCF_003 由入口定義 R1/R2。覆蓋率只表示具對應執行路徑。

## 能力盤點

| 能力 | 目前狀態與驗證範圍 |
| --- | --- |
| 原表及期間 | 已實作。原始 iXBRL、兩期 FY 標籤與來源可追溯。KO 的調節及財務欄位有離線原表比對。跨公司各科目仍需逐項驗收。 |
| 13 訊號與自動選題 | 已實作及局部驗證。沿用原公式與門檻，保留所有 Signal ID 並依 Question ID 去重。low_interest_coverage 可產生財務觀察；revenue_profit_divergence 依個別獲利下降結果決定額外題。 |
| 15 題與 Registry | 需求皆有執行或保留缺口的路徑。CA／CL 的報表日期由 Python 驗證。KO Q_OCF_003 的兩項需求已以原表驗證，六題後加 R1 與利息費用於保存 KO 資料驗證；其他公司和 R2 尚有未驗證項目。 |
| Q_DEBT_001 | R1/R3 已接入。KO 四筆標籤候選待人工核可，融資租賃範圍待確認。模擬核可驗證 R1 與 R3 partial，R2 目前只有模擬缺證驗證。 |
| Concept Discovery 與核可 | 同值反查及缺值時的標籤搜尋均已實作，KO 離線案例通過。核可限同公司、文件、科目、期間和來源，跨公司與格式仍待驗證。 |
| 檢索、語意與生成 | 既有 Top 15 與 Mini/B2/Sol 路徑已實作；已有固定案例和部分真實測試。直接證據漏召回及錯誤授權仍有開放案例。 |
| 一鍵與 Markdown | 已實作。保存的 KO、NVIDIA 既有執行已有報告或逐題輸出。最新組合的正式跨公司端到端驗收仍待執行。 |

## 最終驗收矩陣

| 階段 | 案例／資料 | 預期結果與通過標準 |
| --- | --- | --- |
| 離線 | Apple、Starbucks、Walmart 的 Stage 6C 固定 18 題；Microsoft Router Holdout；NVIDIA FY2025 保存輸出；KO 原始 10-K、Company Facts | 每個支持的數值對到正確原表、公司、期間、合併範圍、單位、正負號及精度。數值差異逐筆定位。 |
| 離線 | KO 利息費用及長債；原表不符、缺 Concept、無候選、拒絕、核可後重驗證、多候選衝突 | 原始錯誤與診斷保留；待審或衝突候選零筆進入計算。KO 利息核可重驗通過時 6.03× → 8.32×；四筆長債未核可時 R1/R3 留缺口。模擬核可僅測流程。 |
| 離線 | 13 訊號及其選題映射、全部 15 題與固定 Requirements；KO weak_cash_conversion；共享題測試 | 依原門檻判定。共享題只出現一次且保留所有觸發來源。執行結果含各 Requirement，未進算式的來源明確保留原因。 |
| 真實 LLM | Starbucks p0487 的 OCF／存貨對照、Apple p0287、Microsoft OPM、NVIDIA p0428／營收、Walmart p0443、KO 長債揭露 | 封存候選與輸出。逐項人工比對引文、支持、部分支持與範圍。零錯誤的完整支持或重大錯誤歸因。漏召回可以保留缺口，不能捏造原因。限制及來源須傳到 Final Answer。 |
| End-to-End | 以 KO 和 NVIDIA 股票代碼各跑一次，從 SEC 匯入到單份報告。運行固定申報期驗收時使用相應的已保存年度作獨立對照，若最新期不同則記下變更 | 能生成報告並追溯申報、選題、模型階段、成本及缺口。至少一案含已觸發訊號。部分支持與未核可保留，無聲略過 Requirement 或錯誤財務歸因均為失敗。 |
| End-to-End 失敗路徑 | SEC 來源不可用或輸入不合法、報表對應缺失、模型失敗 | 有明確錯誤與缺口，無假成功；可用的已驗證資訊留在輸出。 |

離線資產入口：[固定 18 題](../stage6c-mvp-integration/comparison.json) · [Microsoft 保留案例](../stage6c-router-holdout/out-of-sample.json) · [NVIDIA FY2025](../stage6c-mvp-live/README.zh-TW.md) · [NVIDIA 一鍵](../s3-prompt-regression/ONE_CLICK.zh-TW.md) · [KO 一鍵](../s3-question-coverage-integration/README.zh-TW.md) · [KO 債務](../s3-debt-implementation/README.zh-TW.md)。

## 驗收費用與缺口

以下為依過去保存的成本和用量做的預算估算，尚未執行。語意驗收預留 12 次 Mini 評估、最多少量 4 次 Sol 及 8 次 Mini 組答，約 USD 0.20–0.32。兩次一鍵約 USD 0.05–0.12（過去 NVIDIA 一鍵約 USD 0.04344，KO 流量視選題與觸發情況）。兩階段合計約 **USD 0.25–0.44**；新年度段落數與觸發數可能改變總用量。

阻礙是部分題目缺獨立的真實語意／端到端樣本、KO 長債四筆未核可及融資租賃範圍未確定、R3 尚有 USD 1,080M 未調節差額。待審狀態、保守缺口和可追溯證據可以驗收。自動 R3 補查屬 deferred。正式驗收仍待專案開發者確認。

## 離線測試結果與版本基準

本次從專案 Python 執行 pytest 全套測試，145 passed、0 failed、0 xfailed、0 skipped。舊版 KO 利息曾因 Company Facts 與原表 Concept 不同而預期失敗；目前既有測試已覆蓋核可後重驗，現行套件無 xfail。另將既有債務重播腳本複製到可寫工作區執行，四筆待核可候選、雙路搜尋與 Registry 均通過，原始核可檔維持原狀。首次直接重播的斷言已完成，但封存目錄寫入被拒，副本重跑正常。

Repository 尚無可解析的 Git HEAD。baseline.json 以正式入口、Prompt 來源、Router、Mapping、已保存驗收資料及核心 Python 檔的 SHA-256 指紋識別本版，並保存模型及排序設定。acceptance-offline.xml 保存逐項 pytest 結果。未覆蓋項目為各題的最新真實 LLM 語意、跨公司完整一鍵驗收，以及 KO 長債的正式人工核可與完整 R3 勾稽。正式驗收尚未開始。
