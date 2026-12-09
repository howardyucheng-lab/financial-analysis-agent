# S3｜證據充分性與缺口驗證

2026-12-05。原本 unsupported 缺口只寫未確認，未明確限定為「目前檢索取得的證據」。本次最小修改讓 partial／unsupported 的 Registry 原因包含這個範圍。若 Evaluator 執行失敗，獨立顯示評估失敗，避免把程式錯誤說成檢索不足。Registry 及最終輸出既有缺口清單沿用。

| 驗證案例 | 結果與限制 |
| --- | --- |
| NVIDIA 營收即時重跑 | R2 partial。答案保留美國地區範圍，合併原因缺口明確註明目前取得的證據不足。原始 10-K 有相關合併解釋，本次候選未找到。Mini 評估理由另把營業利益段落列作相關支持，未被最終答案引用，評估理由仍待改善。 |
| NVIDIA 期末存貨即時重跑 | R2 unsupported，沒有因果主張，缺口明確限定目前取得的證據。 |
| NVIDIA 營業現金流即時重跑 | R2 partial，p0451 的當期營收成長線索和缺口均保留；數值來自 Python 原表。 |
| Walmart 存貨既有候選離線回放 | p0443 不在固定候選，R2 unsupported，數值與缺口保留。不得宣稱財報無揭露。 |
| Walmart p0443 固定輸入控制 | 原文指出存貨與應收款的群組關係，原 Guard 回傳 partial、保留引用與缺口。它不在上述 Walmart 固定候選，不代表正式檢索已找回。 |
| Starbucks OCF 已有充分來源的離線案例 | supported；p0487 的當期原因及抵銷有來源，Registry 無 R2 缺口。 |

三筆 NVIDIA 執行從 SEC 讀取 10-K、Company Facts，建立段落向量、查詢、評估、Registry 與最終輸出。三題完成，數值及來源保留。來源資料引用有效、缺口儲存完整，原文判斷仍需人工覆核。原始資料、查詢與模型輸出保存在 live/。執行入口仍需申報身分、期末日與題目，尚非單純股票代碼的一鍵全題測試。

相關 Registry 及數值組裝測試 7 項通過。此次 Mini Evaluator 3 次、Final Answer 2 次、無 Sol 呼叫。Embedding 55,716 Tokens；生成模型輸入 10,525、輸出 2,355 Tokens，按標準牌價估算約 USD 0.01961。FY 標籤由本期、前期兩份 10-K 取得。未修改檢索、Router 或模型設定。
