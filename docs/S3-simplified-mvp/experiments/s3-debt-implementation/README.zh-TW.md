# S3｜長期債務與標籤候選搜尋

2026-12-06。Coca-Cola 原表離線重播。新增長債科目的共用 label_aliases，以精確或規格化標籤發現候選。候選限於已辨識的合併資產負債表、同公司無維度 USD 時點 context、可核對的呈現值和錨點。原始 Company Facts 缺項每次都記為 concept_not_found，找不到候選另記 candidate_not_found。沒有 aliases 另記 label_aliases_not_configured。標籤路徑的 Company Facts 金額檢查維持 unavailable。診斷輸出至 Log、concept-diagnostics.json、screening.json 與分析報告。

## Coca-Cola 與登記結果

| 項目 | 結果 |
| --- | --- |
| 正式候選 | 4 筆 pending_approval，2024／2025 流動與非流動部分；原有核可檔各筆狀態不變 |
| 已核對原表 | 2024 USD 43,023M，2025 USD 43,941M，變動 +918M、約 +2.13% |
| FY2025 長債 MD&A | 發行淨額 673M，償還 835M |
| R3 模擬結果 | partial，初步差額 +1,080M；需調節帳面價值及現金流口徑 |
| R2 | 沿用既有 RAG；離線測試以固定 unsupported 回應驗證接通，未驗證即時模型回答 |

核可前 R1 和 R3 保留資料缺口。核可 CLI 的標籤路徑須指定 --finance-lease-scope included 或 excluded，記錄方式沿用原有審核人、時間與理由。新分析以 --concept-mappings 指向核可檔。每次重驗原表錨點、金額與適用範圍。口徑衝突會保留缺口。對目前 KO 候選，融資租賃包含範圍仍待人工確認，測試 scope 只是假資料。

正常概念、舊同值反查、標籤成功與失敗、缺 aliases、拒絕、模擬核可、錯誤錨點、互相衝突的租賃範圍與審核紀錄、缺融資數字、重複錯誤以及 R1/R2/R3 狀態已離線核對。MD&A 擷取目前只支援可確認的兩段披露格式；其他格式會保留 R3 缺口。既有合併報表及 RAG 入口沿用原方式。API 呼叫 0。R1 映射 15/15 代表程式覆蓋。

[原始長債診斷](../ko-debt-diagnosis.md)
