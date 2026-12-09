# BC-46｜利息費用原表口徑檢查

## 問題與處理

PEP 10-K FY2024／FY2025 的原表列是 `Net interest expense and other`，雖然標有 `us-gaap:InterestExpense`，且與 Company Facts 金額一致，仍不能直接當作獨立利息費用。原流程只核對 Concept、原表位置、期間、單位與數值，沒有檢查列名。

在現有 `validate_facts()` 中，僅對 `interest_expense` 新增保守的原表列名檢查：明確的 `Interest expense` 與明示扣除資本化利息的列名可繼續原驗證；`net interest ... and other`、扣除利息收入、局部公司範圍或無法確認的標籤不放行。若同一數值同時匹配到不相容的列，也保守保留缺口。這不是新的 Concept Mapping 或 LLM 判斷，未更改財務公式及訊號門檻。

`process()` 將 `accounting_scope_mismatch`、原表列名與錨點傳入現有診斷；Markdown 報告會顯示這些資訊。它不會僅因標籤相近自動核可其他 Concept；其他候選仍須依既有人工作業和原表重驗。這次僅補利息數據的診斷，不處理 Scope 候選報告問題 BC-47。

## 驗證結果

| 驗證 | 預期 | 實際 |
| --- | --- | --- |
| PEP 原表 | 淨利息及其他不可進入獨立利息費用 | 兩期被拒，保留 `f-112`／`f-111` 原表錨點與列名 |
| PEP 訊號 | 兩項利息保障 unavailable，其他科目照常 | 兩項均 unavailable；`revenue_profit_divergence` 仍 triggered |
| PEP 選題 | 不再因錯誤利息訊號選 Q_INT | 離線重跑正式資料／選題路徑由 6 題變 5 題，Q_INT 未選；其他五題仍在 |
| KO 已核可 Concept | 原表確為 `Interest expense`，經重驗可用 | 既有回歸通過，兩期 1,656M／1,654M，兩項利息保障均 not_triggered |
| 原表診斷 | 報告顯示來源列名與錨點 | mock 報告回歸通過 |

正式專案完整 pytest：**155 passed**。PEP 使用先前保存的 SEC 10-K 與 Company Facts 離線重跑；KO 使用既有經核可的測試資料。沒有新 SEC、Embedding 或 LLM 呼叫。PEP 前後輸出分別保存在原驗收資料及 `PEP-interest-offline-after.json`。

## 限制

列名檢查是保守防護，不是完整會計語意認證。其他合法寫法若不能明確證明獨立口徑，可能被標成 unavailable；標籤看似一致也不能取代對財報附註與會計定義的人工核對。尚未用所有公司與標籤進行跨公司驗證。已凍結的先前正式驗收 SHA-256 基準現在因程式修改失效，下一次正式驗收前需重新建立基準；此次未重新跑付費驗收，也未修改 Scope、檢索、Prompt 或 Router。
